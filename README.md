<p align="center">
  <img src="assets/logo.png" alt="ThermoForge Logo" width="140">
</p>

<h1 align="center">ThermoForge</h1>

<h3 align="center">Engineering Analysis Studio</h3>

<p align="center">
  <i>Integrating Engineering, Computation, and Innovation.</i>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-1.0.0--RC2-blue" alt="Version">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB" alt="Python">
  <img src="https://img.shields.io/badge/GUI-PySide6-41CD52" alt="GUI">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6" alt="Platform">
  <img src="https://img.shields.io/badge/Status-Release%20Candidate-orange" alt="Status">
  <img src="https://img.shields.io/badge/Mode-Offline-success" alt="Mode">
</p>

---

## Overview

**ThermoForge Engineering Analysis Studio** is an integrated desktop application designed for thermal engineering, numerical analysis, scientific visualization, CFD data post-processing, and engineering documentation.

The application brings multiple engineering analysis tools into a unified, offline, user-friendly environment for students, researchers, and engineering professionals.

## Key Features

- Modern dark-themed graphical user interface
- Analytical engineering calculations
- Interactive scientific graphs
- Material property management
- CFD data post-processing
- Automated engineering report generation
- PDF, Word, Excel, and CSV export
- Responsive interface and collapsible navigation
- Offline operation

## Engineering Modules

| Module | Functionality |
|---|---|
| Dashboard | Centralized engineering workspace |
| Heat Transfer | Conduction, convection, and radiation calculations |
| Heat Sink Analysis | Thermal performance and heat sink calculations |
| Dimensionless Numbers | Engineering dimensionless parameter calculations |
| Material Database | Material properties, comparison, and custom records |
| CFD Data Analyzer | Numerical data analysis and scientific visualization |
| Report Generator | Engineering documentation and technical reports |

## Material Database

The development version includes 150 reference material records covering different engineering material categories.

Features include:

- Material search and category filtering
- Thermal and physical property comparison
- Custom material creation, editing, and deletion
- SQLite-based local storage
- Excel and CSV export
- Scientific graph visualization

Reference properties are preliminary and should be independently verified before engineering design applications.

## CFD Data Analyzer

- CSV, TXT, and Excel data import
- Statistical analysis
- Residual convergence visualization
- Mesh sensitivity analysis
- Benchmark validation
- Multi-case comparison
- Thermal and flow calculations
- Graph customization
- Session management
- High-resolution graph export

ThermoForge is a CFD post-processing application, not a standalone CFD solver.

## Report Generator

- Engineering report templates
- Automatic report population for supported analyses
- Editable report content
- Scientific equations and numerical tables
- Graph and image attachments
- Professional cover pages
- PDF and editable Word export

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| PySide6 | Desktop graphical interface |
| Matplotlib | Scientific visualization |
| NumPy | Numerical operations |
| SQLite | Material database |
| OpenPyXL | Excel export |
| ReportLab | PDF generation |
| Python-docx | Word document generation |
| PyInstaller | Windows executable packaging |

## Application Screenshots

Application screenshots will be added here.

## Project Structure

```text
ThermoForge/
├── src/
│   ├── materials/
│   ├── ui/
│   └── visualization/
├── main.py
├── requirements.txt
├── README.md
├── CHANGELOG.md
└── LICENSE
```

## Installation

Clone the repository or download the source code.

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```powershell
python -m pip install -r requirements.txt
```

Launch the application:

```powershell
python main.py
```

**Note:** Public database initialization and resource packaging are currently being prepared. Some modules may require additional local resources.

## Development Roadmap

- [x] Core engineering analysis modules
- [x] Material database development
- [x] CFD data post-processing
- [x] Scientific graph export
- [x] PDF and Word report generation
- [x] Initial Windows executable build
- [ ] Complete standalone application testing
- [ ] Public reference database distribution
- [ ] Windows security review
- [ ] Professional Windows setup installer
- [ ] Stable v1.0.0 release
- [ ] Expanded engineering analysis capabilities

## Release Status

**Current version:** v1.0.0 RC2

ThermoForge is currently under active development. The initial Windows executable has been generated and submitted to Microsoft Security Intelligence for review.

The standalone executable is not yet available as a verified public release.

## Engineering Disclaimer

ThermoForge is intended for educational, research, and preliminary engineering analysis purposes.

Users must independently validate numerical results, material properties, assumptions, and boundary conditions before applying them to safety-critical or industrial engineering systems.

## Developer

**Arnab Pramanik**

B.Tech — Mechanical Engineering

Ghani Khan Choudhury Institute of Engineering and Technology (GKCIET), India

Interests: Thermal Engineering, CFD, Numerical Simulation, Scientific Computing, and Engineering Software Development.


## Application Screenshots

### 1. Engineering Dashboard
![Engineering Dashboard](assets/screenshots/dashboard.png)

### 2. Heat Transfer Analysis
![Heat Transfer Analysis](assets/screenshots/heat-transfer.png)

### 3. Heat Sink Analysis
**Geometry and Operating Parameters**

![Heat Sink Parameters](assets/screenshots/heat-sink-input.png)

**Thermal Performance and Temperature Distribution**

![Heat Sink Results](assets/screenshots/heat-sink-results.png)

### 4. Dimensionless Numbers
![Dimensionless Numbers](assets/screenshots/dimensionless-input.png)

![Flow Regime Visualization](assets/screenshots/dimensionless-results.png)

### 5. Engineering Material Database
![Material Database](assets/screenshots/material-database.png)

![Material Properties](assets/screenshots/material-table.png)

![Thermal Conductivity Comparison](assets/screenshots/material-comparison.png)

### 6. CFD Data Analyzer
![CFD Data Analyzer](assets/screenshots/cfd-data-analyzer.png)

**Residual Convergence Analysis**

![Residual History](assets/screenshots/cfd-residuals.png)

**Mesh Independence Study**

![Mesh Independence](assets/screenshots/cfd-mesh.png)

**Benchmark Validation**

![Benchmark Validation](assets/screenshots/cfd-validation.png)

> CFD screenshots demonstrate application functionality using synthetic demonstration datasets.


### 7. About ThermoForge
![About ThermoForge](assets/screenshots/about.png)

---

## Development Team

| Name | Role | Affiliation | GitHub |
| :--- | :--- | :--- | :--- |
| **Arnab Pramanik** | Founder & Lead Developer | Mechanical Engineering, GKCIET | [@arnabpramanik03](https://github.com/arnabpramanik03) |
| **Alipsa Basu** | Research & Development Contributor, Project Collaborator | Mechanical Engineering, GKCIET | [@alipsabasu25](https://github.com/alipsabasu25) |


## License

**Copyright © 2026 Arnab Pramanik. All Rights Reserved.**

ThermoForge Engineering Analysis Studio is proprietary software.

Unauthorized reproduction, modification, redistribution,
or commercial use is prohibited except as permitted by
the applicable license or with prior written permission
from the copyright holder.

For complete licensing terms, refer to the [LICENSE](LICENSE) file.

Third-party libraries remain subject to their respective licenses.

---

**ThermoForge Engineering Analysis Studio**

*Integrating Engineering, Computation, and Innovation.*

