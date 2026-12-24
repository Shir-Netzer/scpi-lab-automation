# SCPI Power Supply Lab Automation (PyVISA-sim)

A Python-based lab automation project simulating an automated voltage sweep on a programmable power supply (PSU) using **SCPI** commands, **PyVISA**, and **PyVISA-sim**.

The project demonstrates end-to-end instrument control, error handling, data logging to CSV, and visualization—built to run without physical lab hardware while remaining easily adaptable to a real benchtop PSU.

## Features
- **SCPI Instrument Simulation:** Models a programmable PSU (`0–30 V`) via `PyVISA-sim` YAML configuration (`*IDN?`, `*RST`, `:SOUR:VOLT`, `:MEAS:VOLT?`, `SYSTem:ERRor?`).
- **Automated Voltage Sweep:** Executes a configurable sweep from `1 V` to `12 V`, verifies readback values, and simulates realistic measurement noise.
- **Error Handling & Cleanup:** Checks instrument error queues after commands and safely resets the output and closes VISA resources on exit.
- **Data Logging & Plotting:** Exports sweep results to CSV and generates a Set vs. Measured voltage plot using `Matplotlib` (`Agg` backend).

## Project Structure
```text
scpi-lab-automation/
├── config/
│   └── mock_device.yaml      # PyVISA-sim device definition (PSU)
├── src/
│   ├── test_connection.py    # Basic *IDN? communication check
│   └── run_test.py           # Main voltage sweep, CSV logger & plotter
├── OUTPUT/
│   ├── voltage_sweep.csv     # Generated sweep measurements
│   └── voltage_sweep.png     # Generated performance plot
├── requirements.txt
├── .gitignore
└── README.md