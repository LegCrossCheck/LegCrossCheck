import CoreBluetooth
import Foundation

/// Finds the two CrossCheck nodes, keeps them connected, and turns their
/// Nordic UART notifications back into JSON lines.
final class BLEHub: NSObject {
    static let uartService = CBUUID(string: "6E400001-B5A3-F393-E0A9-E50E24DCCA9E")
    static let uartTX = CBUUID(string: "6E400003-B5A3-F393-E0A9-E50E24DCCA9E")   // node -> phone

    var onState: ((CBManagerState) -> Void)?
    var onConnection: ((Side, Bool) -> Void)?
    var onLine: ((Side, [String: Any]) -> Void)?

    private var central: CBCentralManager!
    private var peripherals: [Side: CBPeripheral] = [:]
    private var buffers: [UUID: Data] = [:]
    private var enabled = false

    override init() {
        super.init()
        central = CBCentralManager(delegate: self, queue: .main)
    }

    func start() {
        enabled = true
        scanIfNeeded()
    }

    func stop() {
        enabled = false
        central.stopScan()
        for p in peripherals.values { central.cancelPeripheralConnection(p) }
        peripherals.removeAll()
        buffers.removeAll()
    }

    private func scanIfNeeded() {
        guard enabled, central.state == .poweredOn else { return }
        let connected = peripherals.values.filter { $0.state == .connected }.count
        if connected < 2 && !central.isScanning {
            central.scanForPeripherals(withServices: [Self.uartService])
        } else if connected == 2 && central.isScanning {
            central.stopScan()
        }
    }

    private func side(of p: CBPeripheral) -> Side? {
        peripherals.first { $0.value.identifier == p.identifier }?.key
    }

    private func side(forName name: String?) -> Side? {
        guard let name else { return nil }
        if name.hasSuffix("-A") { return .left }
        if name.hasSuffix("-B") { return .right }
        return nil
    }
}

extension BLEHub: CBCentralManagerDelegate {
    func centralManagerDidUpdateState(_ central: CBCentralManager) {
        onState?(central.state)
        if central.state == .poweredOn { scanIfNeeded() }
    }

    func centralManager(_ central: CBCentralManager, didDiscover peripheral: CBPeripheral,
                        advertisementData: [String: Any], rssi RSSI: NSNumber) {
        let name = advertisementData[CBAdvertisementDataLocalNameKey] as? String ?? peripheral.name
        guard enabled, let side = side(forName: name), peripherals[side] == nil else { return }
        peripherals[side] = peripheral
        peripheral.delegate = self
        central.connect(peripheral)
    }

    func centralManager(_ central: CBCentralManager, didConnect peripheral: CBPeripheral) {
        buffers[peripheral.identifier] = Data()
        peripheral.discoverServices([Self.uartService])
        if let s = side(of: peripheral) { onConnection?(s, true) }
        scanIfNeeded()
    }

    func centralManager(_ central: CBCentralManager, didFailToConnect peripheral: CBPeripheral, error: Error?) {
        if enabled { central.connect(peripheral) }
    }

    func centralManager(_ central: CBCentralManager, didDisconnectPeripheral peripheral: CBPeripheral, error: Error?) {
        if let s = side(of: peripheral) { onConnection?(s, false) }
        // Keep a pending connection open: iOS reconnects as soon as the node is back in range.
        if enabled { central.connect(peripheral) }
        scanIfNeeded()
    }
}

extension BLEHub: CBPeripheralDelegate {
    func peripheral(_ peripheral: CBPeripheral, didDiscoverServices error: Error?) {
        for s in peripheral.services ?? [] where s.uuid == Self.uartService {
            peripheral.discoverCharacteristics([Self.uartTX], for: s)
        }
    }

    func peripheral(_ peripheral: CBPeripheral, didDiscoverCharacteristicsFor service: CBService, error: Error?) {
        for c in service.characteristics ?? [] where c.uuid == Self.uartTX {
            peripheral.setNotifyValue(true, for: c)
        }
    }

    func peripheral(_ peripheral: CBPeripheral, didUpdateValueFor characteristic: CBCharacteristic, error: Error?) {
        guard let chunk = characteristic.value, let side = side(of: peripheral) else { return }
        var buf = buffers[peripheral.identifier] ?? Data()
        buf.append(chunk)
        // The firmware splits each line into BLE-sized pieces; rebuild lines on '\n'.
        while let nl = buf.firstIndex(of: 0x0A) {
            let line = buf[buf.startIndex..<nl]
            buf.removeSubrange(buf.startIndex...nl)
            if let obj = try? JSONSerialization.jsonObject(with: line) as? [String: Any] {
                onLine?(side, obj)
            }
        }
        if buf.count > 4096 { buf.removeAll() }   // lost a newline somewhere; start over
        buffers[peripheral.identifier] = buf
    }
}
