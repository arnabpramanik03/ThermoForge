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

---

## Overview

**ThermoForge Engineering Analysis Studio** is an integrated Windows desktop application designed for thermal engineering, numerical analysis, scientific visualization, CFD data post-processing, and engineering documentation.

ThermoForge combines analytical engineering calculations, material property management, numerical data analysis, and automated technical reporting within a unified offline workspace.

The application is designed for engineering students, academic researchers, and engineering professionals working with thermal systems, numerical simulations, and scientific data.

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
- [Installation](#installation)
- [Development Roadmap](#development-roadmap)
- [Release Status](#release-status)
  - [Distribution Package Verification](#distribution-package-verification)
- [Development Team](#development-team)
- [Engineering Disclaimer](#engineering-disclaimer)
- [License](#license)

---

## Key Features

- Integrated offline workspace for thermal engineering and numerical analysis
- Analytical heat transfer, heat sink and dimensionless number calculations
- Local SQLite material database with custom records and property comparisons
- CFD data post-processing, statistical analysis and interactive scientific visualization
- Automated technical reporting across supported engineering modules
- Publication-quality graphs and PDF, Word, Excel and CSV export capabilities
- Export destination validation and retry support
- Optimized startup with on-demand module initialization
- Responsive layouts, collapsible navigation and adaptive light and dark themes
- Offline operation without external API dependencies

## Engineering Modules

| Module | Functionality |
| :--- | :--- |
| **Dashboard** | Centralized engineering workspace and module navigation |
| **Heat Transfer** | Conduction, convection, and radiation calculations |
| **Heat Sink Analysis** | Heat sink geometry and thermal performance calculations |
| **Dimensionless Numbers** | Calculation of engineering dimensionless parameters |
| **Material Database** | Material properties, scientific comparison, and custom records |
| **CFD Data Analyzer** | Numerical data analysis, validation, and scientific visualization |
| **Report Generator** | Automated engineering documentation and technical reporting |
| **About** | Application information and development team credits |

## Material Database

ThermoForge includes 150 reference material records covering different engineering material categories.

### Capabilities

- Material search and category filtering
- Single-click material details
- Improved material selection highlighting
- Thermal and physical property comparison
- Custom material creation, editing, and deletion
- SQLite-based local data management
- Scientific graph visualization
- Linear and logarithmic graph scales
- Excel and CSV export

Reference material properties are intended for preliminary engineering analysis and must be independently verified before practical design applications.

## CFD Data Analyzer

The CFD Data Analyzer provides an integrated environment for processing numerical simulation results and engineering datasets.

### Capabilities

- CSV, TXT, and Excel data import
- Statistical data analysis
- Residual convergence visualization
- Mesh independence and sensitivity studies
- Benchmark validation
- Multi-case comparison
- Thermal and flow calculations
- Graph customization
- Analysis session management
- High-resolution graph export

ThermoForge is a CFD post-processing and analytical application. It does not replace a dedicated CFD solver.

## Report Generator

The scientific report engine transforms completed engineering analyses into structured technical documentation within an integrated offline workspace.

### Capabilities

- Automatic collection of completed engineering analyses
- Combined reports across supported engineering modules
- Result-dependent scientific summaries and conclusions
- Numbered equations, tables, figures, and captions
- Material property provenance and reference information
- Publication-quality graphs with white report backgrounds
- Editable report content and manual draft protection
- Author, department, and institution information
- Professional PDF and editable Microsoft Word export
- Export destination validation and alternative location selection
- Persistent last successful export directory
- Atomic document saving to protect existing reports

## Performance and Testing

ThermoForge uses on-demand module initialization to reduce startup overhead while preserving existing engineering functionality.

| Verification | Result |
| :--- | :--- |
| Previous median startup time | 3017.2 ms |
| Optimized median startup time | 361.6 ms |
| Startup time reduction | 88.02% |
| Startup speed improvement | 8.34x |
| Backend regression tests | 28/28 passed |
| Windows GUI integration | Passed |
| Standalone executable launch | Passed |
| Portable ZIP integrity | Passed |
| Extracted portable application launch | Passed |

Startup measurements represent controlled offscreen Python source tests on the development computer. Packaged executable startup performance has not been independently benchmarked.

Standalone and extracted portable application testing was completed on the development computer. Independent clean-machine validation remains pending.

## Technology Stack

| Technology | Purpose |
| :--- | :--- |
| Python | Core application development |
| PySide6 | Desktop graphical user interface |
| NumPy | Numerical computation |
| SciPy | Scientific computing |
| Pandas | Engineering data processing |
| Matplotlib | Scientific plotting and visualization |
| SQLite | Local material database |
| OpenPyXL | Excel document export |
| ReportLab | PDF document generation |
| Python-docx | Microsoft Word document generation |
| PyInstaller | Windows executable packaging |
| Inno Setup | Windows installer configuration |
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

> CFD screenshots demonstrate application functionality using synthetic demonstration datasets. They should not be interpreted as independently validated research results.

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
│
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
├── ThermoForge_Installer.iss
├── version_info.txt
├── README.md
├── CHANGELOG.md
├── LICENSE
└── .gitignore
```

| Directory | Description |
| :--- | :--- |
| `.github/workflows/` | Build automation configuration |
| `RuntimeLicenses/` | Collected third-party license materials (distribution review ongoing) |
| `assets/` | Application branding and screenshots |
| `data/` | Material database, sample datasets, and report template |
| `src/cfd/` | CFD data processing and analytical backend |
| `src/materials/` | Material database management and export utilities |
| `src/thermal/` | Thermal engineering calculation modules |
| `src/ui/` | Application interface and report generation components |
| `src/visualization/` | Scientific visualization and graph export utilities |

## Installation

### Prerequisites

- Windows operating system
- Python 3.14.11 (tested development and packaging environment; other versions have not been independently verified)
- Git
- Internet connection for initial dependency installation

Visual Studio Code is recommended for development but is not required to execute the Python application.

### 1. Clone the Repository

Authorized collaborators can clone the repository using:

```powershell
git clone https://github.com/arnabpramanik03/ThermoForge.git
cd ThermoForge
```

Repository access and GitHub authentication may be required.

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

### 3. Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Launch ThermoForge

```powershell
.\.venv\Scripts\python.exe main.py
```

These commands use the virtual environment directly without requiring PowerShell activation.

> The source installation workflow is intended for authorized development and testing. Dependency compatibility and clean-environment installation are subject to ongoing release validation.

### Portable Windows Build

A standalone Windows x64 portable build generated from source commit `4713fcc` has been tested on the development computer. A subsequent internal portable package has passed archive integrity and payload hash verification.

For authorized private testing, subject to applicable third-party distribution requirements:

1. Extract the complete portable ZIP archive.
2. Open the extracted ThermoForge folder.
3. Keep ThermoForge.exe and the _internal directory together.
4. Launch ThermoForge.exe.

A separate Python installation is not required for the packaged application.

Keep Windows security enabled. If application control prevents execution, do not bypass the security restriction.

Public distribution remains pending third-party licensing clarification and additional release validation.

## Development Roadmap

### Implemented

- [x] Core engineering analysis modules
- [x] Heat transfer and heat sink calculations
- [x] Dimensionless number calculations
- [x] Engineering material database
- [x] Custom material management
- [x] CFD data post-processing
- [x] Scientific graph visualization and export
- [x] Automated engineering report generation
- [x] PDF and Word document export
- [x] Responsive application layouts
- [x] Adaptive light and dark themes
- [x] Optimized startup and lazy module loading
- [x] Scientific report engine and publication-quality graphs
- [x] Export reliability improvements
- [x] Backend and GUI regression testing
- [x] Standalone Windows executable build
- [x] Portable ZIP integrity verification
- [x] Same-computer portable launch testing
- [x] Windows installer configuration
- [x] Windows test installer compilation
- [x] MSIX test package compilation and integrity verification
- [x] Development team integration

- [x] Microsoft security review of audited executable
- [x] Third-party license collection and inventory
- [x] Initial technical Qt library replacement tests
- [x] Proprietary Freeware License documentation

### Release Validation

- [ ] Independent clean-environment installation and runtime validation
- [ ] Final third-party attribution, corresponding source and distribution compliance
- [ ] Code signing and Windows application-control compatibility evaluation
- [ ] Verified Windows installer and portable distribution
- [ ] Microsoft Store distribution evaluation, including LGPL replacement rights

### Future Enhancements

- [ ] Expanded automated testing
- [ ] Extended material property source verification
- [ ] Stable v1.0.0 release after release validation
- [ ] Expanded engineering analysis capabilities

## Release Status

| Parameter | Status |
| :--- | :--- |
| Current Application Version | v1.0.0 RC2 |
| Latest Tested Application Build | `4713fcc` |
| Development Stage | Release Candidate |
| Target Platform | Windows x64 |
| Core Application Development | Completed |
| Backend Regression Testing | 28/28 passed |
| GUI Integration and Local Runtime Testing | Passed on development computer |
| Standalone Executable | Built and locally tested |
| Microsoft Security Review | Not malware — review completed for audited executable |
| Third-Party License Documentation | Collected and drafted; final review pending |
| Independent Clean-Machine Testing | Pending |
| Public Binary Distribution | Pending compliance and release validation |
| Microsoft Store Availability | Not yet published |
| Software License | Proprietary Freeware |

### Distribution Package Verification

| Distribution Format | Verification Result |
| :--- | :--- |
| Windows x64 Setup.exe | Compilation passed; unsigned installer execution blocked by Windows application control |
| Windows x64 Portable ZIP | 1,421 files verified; zero hash mismatches |
| Windows x64 MSIX | Package version 1.0.4.0; 1,408 payload files verified; zero hash mismatches |

All three packages are internal test candidates. The installer and MSIX are unsigned; installation and uninstallation have not been validated. MSIX package integrity verification does not establish runtime compatibility or Microsoft Store certification.

On December 22, 2026, Microsoft Security Intelligence completed its review of the audited executable from commit `4713fcc`, with a determination of **Not malware**. Local execution with Smart App Control enabled was verified following remediation. The subsequent unsigned test installer was blocked by application control. These results do not establish universal Windows compatibility or Microsoft certification.

Initial Qt library replacement tests verified five of six selected replacement libraries loaded in the packaged application; all six were verified in an isolated Python runtime. This is limited technical evidence, not final LGPL compliance clearance. Corresponding source, copyright attribution, remaining replacement rights and MSIX-specific obligations remain under review. Updated compliance materials must be incorporated into any eventual public distribution.

Release history and development updates are documented in the [CHANGELOG](CHANGELOG.md).

**Release page (authorized collaborators):** [ThermoForge v1.0.0 RC2](https://github.com/arnabpramanik03/ThermoForge/releases/tag/v1.0.0-rc2)

Repository access is currently restricted to authorized collaborators. Public downloads are not yet available.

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

ThermoForge development is managed through GitHub-based version control and authorized project collaboration.

Contributors are encouraged to use dedicated development branches, documented changes, and pull requests for review before integration into the main development branch.

## Engineering Disclaimer

ThermoForge is intended for educational purposes, academic research, scientific data visualization, and preliminary engineering analysis.

Users must independently validate:

- Numerical calculations and analytical models
- Material properties and reference data
- Engineering assumptions
- Boundary conditions and input parameters
- Numerical simulation results

ThermoForge is not a certified engineering design tool or a replacement for professional engineering judgment.

The software should not be used as the sole basis for safety-critical or industrial engineering decisions.

## License

**Copyright © 2026 Arnab Pramanik. All Rights Reserved.**

ThermoForge Engineering Analysis Studio is proprietary freeware.

Authorized distributions may be used without license fees
for personal, educational, academic, research, professional,
and commercial purposes.

Ownership of the original application remains with the
copyright holder.

Unauthorized redistribution, resale, rebranding, and
proprietary source code modification remain restricted,
subject to applicable law and third-party licensing rights.

Nothing in the proprietary license overrides applicable
LGPL rights, including library modification, replacement,
relinking, and reverse engineering for debugging such
modifications.

For complete terms, refer to the [LICENSE](LICENSE) file.

Third-party components remain governed by their respective licenses. Applicable rights to obtain corresponding source and other required materials are preserved. Collected license materials are available in [RuntimeLicenses](RuntimeLicenses/); this collection is not a declaration of completed distribution compliance.

Public binary distribution remains pending final compliance
review and independent installation validation.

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
