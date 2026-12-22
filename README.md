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
  <img src="https://img.shields.io/badge/License-Proprietary%20Freeware-lightgrey" alt="License">
</p>

<p align="center">
  <a href="https://github.com/arnabpramanik03/ThermoForge/releases/tag/v1.0.0-rc2"><b>View Release</b></a>
  &nbsp; | &nbsp;
  <a href="#application-screenshots"><b>Application Screenshots</b></a>
  &nbsp; | &nbsp;
  <a href="#development-team"><b>Development Team</b></a>
</p>

---

## Overview

**ThermoForge Engineering Analysis Studio** is an integrated offline Windows desktop application designed for thermal engineering, numerical computation, scientific visualization, CFD data post-processing, material property analysis, and automated engineering documentation.

ThermoForge brings analytical calculations, engineering datasets, scientific graphs, and technical reporting into a unified desktop workspace.

The application is designed to support engineering students, academic researchers, and engineering professionals working with thermal systems, numerical simulations, and scientific data.

The project combines mechanical engineering principles with scientific computing and desktop software development.

## Table of Contents

- [Key Features](#key-features)
- [Engineering Modules](#engineering-modules)
- [Material Database](#material-database)
- [CFD Data Analyzer](#cfd-data-analyzer)
- [Report Generator](#report-generator)
- [Performance and Testing](#performance-and-testing)
- [Technology Stack](#technology-stack)
- [Application Screenshots](#application-screenshots)
- [Project Structure](#project-structure)
- [Installation and Usage](#installation-and-usage)
- [Release Status](#release-status)
- [Development Roadmap](#development-roadmap)
- [Development Team](#development-team)
- [Engineering Disclaimer](#engineering-disclaimer)
- [License](#license)

---

## Key Features

- Integrated offline engineering analysis workspace.
- Analytical heat transfer and heat sink calculations.
- Engineering dimensionless number calculations.
- Reference database containing 150 material records.
- Custom material management and property comparison.
- CFD data post-processing and numerical analysis.
- Interactive scientific graphs and visualization.
- Automated multi-module scientific reporting.
- Professional PDF and editable Word report generation.
- Excel, CSV, and high-resolution graph export.
- Optimized startup and lazy module initialization.
- Responsive layouts and collapsible navigation.
- Adaptive light and dark themes.
- Offline operation without external API dependencies.

## Engineering Modules

| Module | Functionality |
| :--- | :--- |
| **Dashboard** | Centralized engineering workspace and module navigation |
| **Heat Transfer** | Conduction, convection, and radiation calculations |
| **Heat Sink Analysis** | Heat sink geometry and thermal performance evaluation |
| **Dimensionless Numbers** | Engineering dimensionless parameter calculations |
| **Material Database** | Material properties, comparison, and custom record management |
| **CFD Data Analyzer** | Numerical data analysis, validation, and scientific visualization |
| **Report Generator** | Automated engineering documentation and scientific reporting |
| **About** | Application information and development team credits |

## Material Database

ThermoForge includes a reference database containing **150 engineering material records** across different material categories.

### Capabilities

- Material search and category filtering.
- Single-click material details.
- Material selection highlighting.
- Thermal and physical property comparison.
- Custom material creation, editing, and deletion.
- SQLite-based local database management.
- Scientific property visualization.
- Linear and logarithmic graph scales.
- Excel and CSV export.
- Available material property references and provenance.

Reference material properties must be independently verified before practical engineering design applications.

## CFD Data Analyzer

The CFD Data Analyzer provides an integrated environment for processing numerical simulation results and engineering datasets.

### Capabilities

- CSV, TXT, and Excel data import.
- Statistical data analysis.
- Residual convergence visualization.
- Mesh independence and sensitivity studies.
- Benchmark validation.
- Multi-case comparison.
- Thermal and flow calculations.
- Interactive scientific visualization.
- Graph customization.
- Analysis session management.
- High-resolution graph export.

ThermoForge is a CFD data post-processing and analytical application, not a replacement for a dedicated CFD solver.

## Report Generator

The scientific report engine transforms completed engineering analyses into structured technical documentation within an integrated offline workspace.

### Capabilities

- Automatic collection of completed engineering analyses.
- Combined reports across supported engineering modules.
- Result-dependent scientific summaries and conclusions.
- Numbered equations, tables, figures, and captions.
- Material property provenance and reference information.
- Publication-quality graphs with white report backgrounds.
- Editable report content and manual draft protection.
- Author, department, and institution information.
- Professional PDF export.
- Editable Microsoft Word export.
- Export destination validation and retry support.
- Persistent last successful export directory.
- Atomic document saving to protect existing reports.

## Performance and Testing

ThermoForge implements on-demand module initialization and optimized application loading to reduce startup overhead while preserving engineering functionality.

### Startup Optimization

| Performance Parameter | Result |
| :--- | ---: |
| Previous median startup time | 3,017.2 ms |
| Optimized median startup time | 361.6 ms |
| Startup time reduction | 88.02% |
| Startup speed improvement | 8.34× |

### Application Verification

| Verification | Result |
| :--- | :--- |
| Backend regression tests | 28/28 passed |
| Windows GUI integration | Passed |
| Standalone executable build | Completed |
| Local executable launch | Passed |
| Portable ZIP integrity | Passed |
| Extracted portable application launch | Passed |

Startup measurements represent controlled offscreen Python source tests conducted on the development computer. They are not standalone executable performance benchmarks.

Packaged application testing was conducted on the development computer. Independent clean-machine compatibility testing remains pending.

## Technology Stack

| Technology | Purpose |
| :--- | :--- |
| Python | Core application development |
| PySide6 / Qt | Desktop graphical user interface |
| NumPy | Numerical computation |
| SciPy | Scientific computing |
| Pandas | Engineering data processing |
| Matplotlib | Scientific plotting and visualization |
| SQLite | Local material database |
| OpenPyXL | Excel document export |
| ReportLab | PDF report generation |
| Python-docx | Editable Word document generation |
| PyInstaller | Windows executable packaging |
| Git & GitHub | Version control and project collaboration |

---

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

**Input Parameters**

![Dimensionless Numbers](assets/screenshots/dimensionless-input.png)

**Results and Flow Regime Visualization**

![Flow Regime Visualization](assets/screenshots/dimensionless-results.png)

### 5. Engineering Material Database

**Material Database Interface**

![Material Database](assets/screenshots/material-database.png)

**Material Properties**

![Material Properties](assets/screenshots/material-table.png)

**Thermal Conductivity Comparison**

![Thermal Conductivity Comparison](assets/screenshots/material-comparison.png)

### 6. CFD Data Analyzer

**CFD Analysis Workspace**

![CFD Data Analyzer](assets/screenshots/cfd-data-analyzer.png)

**Residual Convergence Analysis**

![Residual History](assets/screenshots/cfd-residuals.png)

**Mesh Independence Study**

![Mesh Independence](assets/screenshots/cfd-mesh.png)

**Benchmark Validation**

![Benchmark Validation](assets/screenshots/cfd-validation.png)

> CFD screenshots demonstrate application functionality using synthetic demonstration datasets. They do not represent independently validated research results.

### 7. About ThermoForge

![About ThermoForge](assets/screenshots/about.png)

---

## Project Structure

Selected repository layout:

```text
ThermoForge/
│
├── .github/
│   └── workflows/
├── RuntimeLicenses/
├── assets/
│   ├── screenshots/
│   ├── logo.png
│   └── ThermoForge.ico
│
├── data/
│   ├── cfd_samples/
│   ├── materials.db
│   └── report_template.docx
│
├── src/
│   ├── cfd/
│   ├── materials/
│   ├── thermal/
│   ├── ui/
│   └── visualization/
│
├── main.py
├── requirements.txt
├── requirements-build.txt
├── requirements-lock.txt
├── ThermoForge.spec
├── ThermoForge_Final.spec
├── version_info.txt
├── README.md
├── CHANGELOG.md
├── LICENSE
└── .gitignore
```

| Directory | Description |
| :--- | :--- |
| `assets/` | Branding, icons, and application screenshots |
| `data/` | Material database, sample datasets, and report templates |
| `src/cfd/` | CFD data processing and analytical backend |
| `src/materials/` | Material database management |
| `src/thermal/` | Thermal engineering calculations |
| `src/ui/` | Desktop interface and report generation |
| `src/visualization/` | Scientific plotting and graph export |
| `RuntimeLicenses/` | Collected third-party license materials |

## Installation and Usage

### Running from Source

The ThermoForge repository is publicly accessible for project demonstration, professional evaluation, and informational purposes.

The following instructions describe the source execution workflow for authorized development and evaluation, subject to the project license.

### Prerequisites

- Windows operating system.
- Python 3.14.11 (tested development environment).
- Git.
- Internet connection for initial dependency installation.

### Step 1 — Clone the Repository

```powershell
git clone https://github.com/arnabpramanik03/ThermoForge.git
cd ThermoForge
```

### Step 2 — Create a Virtual Environment

```powershell
python -m venv .venv
```

### Step 3 — Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Step 4 — Launch ThermoForge

```powershell
.\.venv\Scripts\python.exe main.py
```

Visual Studio Code is optional and is not required to run the application.

### Windows Portable Application

A standalone Windows x64 portable application has been developed and successfully tested locally.

Once the portable package becomes publicly available, users will be able to:

1. Download the portable ZIP archive from GitHub Releases.
2. Extract the complete archive.
3. Keep `ThermoForge.exe` and the `_internal` directory together.
4. Launch `ThermoForge.exe`.

A separate Python installation is not required for the packaged application.

**Public Windows binary downloads are not yet available.**

Windows compatibility can vary according to system configuration and application-control policies. Keep Windows security protections enabled.

## Release Status

| Parameter | Status |
| :--- | :--- |
| Application version | v1.0.0 RC2 |
| Development stage | Release Candidate |
| Platform | Windows x64 |
| Operating mode | Offline |
| Engineering modules | 8 |
| Reference material records | 150 |
| Backend regression tests | 28/28 passed |
| Public source repository | Available |
| Standalone Windows application | Built and locally tested |
| Public Windows binary distribution | Pending |
| Software license | Proprietary Freeware |

The existing RC2 release provides access to its tagged source snapshot. The latest locally tested standalone application was built from commit `4713fcc`.

Public binary distribution is pending completion of third-party distribution requirements and additional compatibility validation.

[View ThermoForge v1.0.0 RC2 on GitHub Releases](https://github.com/arnabpramanik03/ThermoForge/releases/tag/v1.0.0-rc2)

Development history is available in the [CHANGELOG](CHANGELOG.md).

## Development Roadmap

### Completed

- [x] Core engineering analysis modules.
- [x] Heat transfer and heat sink calculations.
- [x] Dimensionless number calculations.
- [x] Reference material database.
- [x] Custom material management.
- [x] CFD data post-processing.
- [x] Scientific visualization and graph export.
- [x] Automated engineering report generation.
- [x] PDF and editable Word export.
- [x] Responsive desktop interface.
- [x] Adaptive light and dark themes.
- [x] Startup optimization.
- [x] Backend regression testing.
- [x] Standalone Windows application development.
- [x] Local portable application testing.
- [x] Public GitHub project repository.

### Future Development

- [ ] Public Windows portable distribution.
- [ ] Additional Windows compatibility testing.
- [ ] Expanded automated testing.
- [ ] Extended material property verification.
- [ ] Additional engineering analysis capabilities.
- [ ] Stable v1.0.0 release.

---

## Development Team

### Arnab Pramanik

**Founder & Lead Developer**

Mechanical Engineering  
Ghani Khan Choudhury Institute of Engineering and Technology (GKCIET), India

[![GitHub](https://img.shields.io/badge/GitHub-arnabpramanik03-181717?logo=github)](https://github.com/arnabpramanik03)

### Alipsa Basu

**Research & Development Contributor**  
**Project Collaborator**

Mechanical Engineering  
Ghani Khan Choudhury Institute of Engineering and Technology (GKCIET), India

[![GitHub](https://img.shields.io/badge/GitHub-alipsabasu25-181717?logo=github)](https://github.com/alipsabasu25)

### Project Collaboration

ThermoForge is developed through GitHub-based version control, engineering research, software development, and authorized project collaboration.

## Engineering Disclaimer

ThermoForge is intended for engineering education, academic research, scientific visualization, and preliminary engineering analysis.

Users must independently verify numerical calculations, material properties, engineering assumptions, input parameters, and generated results.

ThermoForge is not a certified engineering design tool, a dedicated CFD solver, or a replacement for professional engineering judgment.

The application must not be used as the sole basis for safety-critical engineering decisions.

## License

**Copyright © 2026 Arnab Pramanik. All Rights Reserved.**

ThermoForge Engineering Analysis Studio is proprietary freeware.

Authorized distributions may be used without license fees for personal, educational, academic, research, professional, and commercial purposes, subject to the applicable license terms.

Public availability of the source repository does not constitute an open-source license for the proprietary application.

Unauthorized redistribution, resale, rebranding, and proprietary source code modification remain restricted, subject to applicable law and third-party licensing rights.

Third-party components remain governed by their respective licenses. Applicable LGPL rights, including library modification, replacement, relinking, corresponding source access, and reverse engineering for debugging such modifications, are preserved.

For complete terms, refer to the [LICENSE](LICENSE).

Collected third-party license materials are available in [RuntimeLicenses](RuntimeLicenses/).

---

<p align="center">
  <b>ThermoForge Engineering Analysis Studio</b>
</p>

<p align="center">
  <i>Integrating Engineering, Computation, and Innovation.</i>
</p>

<p align="center">
  Copyright © 2026 Arnab Pramanik. All Rights Reserved.
</p>
