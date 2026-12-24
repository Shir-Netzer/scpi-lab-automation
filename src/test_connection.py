from pathlib import Path
import pyvisa

yaml_path = Path(__file__).resolve().parent.parent / "config" / "mock_device.yaml"
rm = pyvisa.ResourceManager(f"{yaml_path}@sim")

print("Resources:", rm.list_resources())

psu = rm.open_resource(
    "TCPIP0::localhost::inst0::INSTR",
    read_termination="\n",
    write_termination="\n",
)

try:
    idn = psu.query("*IDN?")
    print("IDN Response:", idn)
finally:
    psu.close()