"""ThermoForge lazy page registry v1. Existing analysis pages are unchanged."""
from time import perf_counter
from PySide6.QtCore import Qt, QThread
from PySide6.QtWidgets import (
    QApplication, QWidget, QScrollArea, QFormLayout, QLineEdit,
    QComboBox, QAbstractSpinBox, QPushButton, QMessageBox
)
from src.ui.rc2_ui import panelize, prepare_class

# Explicit imports are intentional: Python caches modules and PyInstaller can
# discover these static imports in a future, separately authorized build.
_prepared = set()


def _create(index):
    if index == 1:
        from src.ui.heat_transfer_page import HeatTransferPage as cls
    elif index == 2:
        from src.ui.heat_sink_page import HeatSinkPage as cls
    elif index == 3:
        from src.ui.dimensionless_page import DimensionlessPage as cls
    elif index == 4:
        from src.ui.material_database_page import MaterialDatabasePage as cls
    elif index == 5:
        from src.ui.cfd_analyzer_page import CFDAnalyzerPage as cls
    elif index == 6:
        from src.ui.report_generator_page import ReportGeneratorPage as cls
    elif index == 7:
        from src.ui.release_refinement import AboutPage as cls
    else:
        raise IndexError(index)
    if index in (1, 2, 3) and cls not in _prepared:
        # Capture actual backend calls before the page binds callbacks.
        prepare_class(cls)
        _prepared.add(cls)
    return cls()


def _responsive(page):
    # Same settings as the original rc2_ui.panelize, now on the real page.
    for form in page.findChildren(QWidget):
        ly = form.layout()
        if isinstance(ly, QFormLayout):
            ly.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
            ly.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
    for typ in (QLineEdit, QComboBox, QAbstractSpinBox, QPushButton):
        for w in page.findChildren(typ):
            w.setMinimumHeight(max(30, w.minimumHeight()))
    size = page.minimumSizeHint()
    page.setMinimumSize(max(680, size.width()), max(460, size.height()))


def _sync_theme(window, page, placeholder):
    theme = getattr(window, "theme_manager", None)
    if theme is None:
        return
    # Record original, unconverted explicit styles once. Do NOT recapture the
    # entire window while light mode is active, or reset existing result styles.
    originals = theme.original_styles
    fresh = {w: w.styleSheet() for w in [page, *page.findChildren(QWidget)]
             if w not in originals}
    # Use the original ThemeManager transformation only for the new subtree.
    # No GUI event loop is re-entered, and the original mapping is restored.
    theme.original_styles = fresh
    try:
        theme.apply()
    finally:
        theme.original_styles = originals
    originals.update(fresh)
    originals.pop(placeholder, None)


class LazyPages:
    """Index-compatible registry for existing thermal/material/CFD report code."""
    def __init__(self, window, placeholders):
        self.window = window
        self.placeholders = list(placeholders)
        self.cache = {0: placeholders[0]}
        self.loading = set()
        self.load_ms = {}
        self.scrolls = {}
        for i, placeholder in enumerate(placeholders):
            shell = window.pages.widget(i)
            scrolls = [s for s in shell.findChildren(QScrollArea)
                       if s.widget() is placeholder]
            if len(scrolls) != 1:
                raise RuntimeError("Unexpected ThermoForge page wrapper: " + str(i))
            self.scrolls[i] = scrolls[0]

    def __len__(self):
        return len(self.placeholders)

    def __getitem__(self, index):
        if isinstance(index, slice):
            return [self[i] for i in range(*index.indices(len(self)))]
        if index < 0:
            index += len(self)
        if not 0 <= index < len(self):
            raise IndexError(index)
        # All QWidget creation and theme operations must stay on the GUI thread.
        if QThread.currentThread() != QApplication.instance().thread():
            raise RuntimeError("ThermoForge pages must load on the GUI thread")
        if index in self.cache:
            return self.cache[index]
        if index in self.loading:
            raise RuntimeError("Recursive page initialization: " + str(index))
        self.loading.add(index)
        start = perf_counter()
        page = None
        old = self.placeholders[index]
        scroll = self.scrolls[index]
        attached = False
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            page = _create(index)
            _responsive(page)
            # Keep the old placeholder alive until initialization succeeds.
            _sync_theme(self.window, page, old)
            scroll.takeWidget()
            attached = True
            scroll.setWidget(page)
            self.cache[index] = page
            self.placeholders[index] = None
            old.deleteLater()
            self.load_ms[index] = round((perf_counter() - start) * 1000, 1)
            return page
        except BaseException:
            if attached:
                if scroll.widget() is page:
                    scroll.takeWidget()
                scroll.setWidget(old)
            manager = getattr(self.window, "theme_manager", None)
            if manager is not None:
                manager.original_styles.setdefault(old, old.styleSheet())
                if page is not None:
                    for widget in [page, *page.findChildren(QWidget)]:
                        manager.original_styles.pop(widget, None)
            if page is not None:
                page.deleteLater()
            raise
        finally:
            QApplication.restoreOverrideCursor()
            self.loading.discard(index)


def panelize_lazy(window):
    # Reuse the actual original report toolbars, scrolling and sidebar controls.
    panelize(window)
    window.rc2_pages = LazyPages(window, window.rc2_pages)


def ensure_page(window, index):
    try:
        window.rc2_pages[index]
        return True
    except Exception as exc:
        # Keep the currently displayed page and correct the sidebar selection.
        current = window.pages.currentIndex()
        for i, button in enumerate(window.buttons):
            button.setChecked(i == current)
        QMessageBox.warning(window, "ThermoForge", "Unable to open module: " + str(exc))
        return False
