import csv
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pyvisa

# נתיבים יחסיים למיקום הקובץ (עובד מכל תיקייה בטרמינל)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
YAML_PATH = PROJECT_ROOT / "config" / "mock_device.yaml"
OUTPUT_DIR = PROJECT_ROOT / "OUTPUT"
CSV_PATH = OUTPUT_DIR / "voltage_sweep.csv"
PLOT_PATH = OUTPUT_DIR / "voltage_sweep.png"

RESOURCE_NAME = "TCPIP0::localhost::inst0::INSTR"
VOLTAGES = [float(v) for v in range(1, 13)]  # סוויפ מ-1V עד 12V בקפיצות של 1V


def check_errors(instrument: pyvisa.resources.MessageBasedResource) -> None:
    """בודק את תור השגיאות של המכשיר (SYSTem:ERRor?)."""
    err = instrument.query("SYSTem:ERRor?").strip()
    if not err.startswith("0,"):
        raise RuntimeError(f"Instrument error detected: {err}")


def save_csv(rows: list[dict], output_path: Path) -> None:
    """שומר את תוצאות הסוויפ לקובץ CSV."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["set_voltage_v", "readback_voltage_v", "measured_voltage_v", "error_v"]
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def save_plot(rows: list[dict], output_path: Path) -> None:
    """מייצר ושומר גרף של מתח מוגדר מול מתח נמדד."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    set_v = [r["set_voltage_v"] for r in rows]
    meas_v = [r["measured_voltage_v"] for r in rows]

    plt.figure(figsize=(8, 5))
    plt.plot(set_v, set_v, "--", color="gray", label="Ideal (Set = Measured)")
    plt.plot(set_v, meas_v, "o-", color="#1f77b4", label="Simulated Measurement")
    plt.title("PSU Automated Voltage Sweep (SCPI / PyVISA-sim)")
    plt.xlabel("Set Voltage (V)")
    plt.ylabel("Measured Voltage (V)")
    plt.grid(True, linestyle=":", alpha=0.7)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def main() -> None:
    if not YAML_PATH.exists():
        raise FileNotFoundError(f"Simulation config not found: {YAML_PATH}")

    rm = pyvisa.ResourceManager(f"{YAML_PATH}@sim")
    psu = None
    results: list[dict] = []

    try:
        psu = rm.open_resource(
            RESOURCE_NAME,
            read_termination="\n",
            write_termination="\n",
        )
        psu.timeout = 5000  # 5 שניות

        idn = psu.query("*IDN?").strip()
        print(f"Connected to: {idn}")

        # איפוס המכשיר ובדיקת שגיאות ראשונית
        psu.write("*RST")
        check_errors(psu)

        print("\nStarting voltage sweep...")
        for target_v in VOLTAGES:
            psu.write(f":SOUR:VOLT {target_v:.3f}")
            readback_v = float(psu.query(":SOUR:VOLT?"))

            # בסים של PyVISA-sim אין קשר אוטומטי בין :SOUR:VOLT ל-:MEAS:VOLT?,
            # לכן מדמים רעש מדידה קטן סביב ה-readback כדי לקבל גרף מציאותי.
            # מול חומרה אמיתית מחליפים שורה זו ב: measured_v = float(psu.query(":MEAS:VOLT?"))
            measured_v = readback_v + random.uniform(-0.05, 0.05)
            error_v = measured_v - target_v

            check_errors(psu)

            results.append(
                {
                    "set_voltage_v": round(target_v, 3),
                    "readback_voltage_v": round(readback_v, 3),
                    "measured_voltage_v": round(measured_v, 3),
                    "error_v": round(error_v, 4),
                }
            )
            print(
                f"  Set: {target_v:5.2f} V | Readback: {readback_v:6.3f} V | "
                f"Measured: {measured_v:6.3f} V | Error: {error_v:+.4f} V"
            )

        # החזרת המתח ל-0V בסיום הבדיקה
        psu.write(":SOUR:VOLT 0.0")
        check_errors(psu)

        save_csv(results, CSV_PATH)
        save_plot(results, PLOT_PATH)

        print(f"\nDone! CSV saved to: {CSV_PATH}")
        print(f"Plot saved to: {PLOT_PATH}")

    except pyvisa.VisaIOError as exc:
        print(f"VISA communication error: {exc}")
        raise
    finally:
        if psu is not None:
            psu.close()
        rm.close()


if __name__ == "__main__":
    main()