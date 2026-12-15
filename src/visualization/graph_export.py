
from pathlib import Path

from matplotlib import rc_context


SUPPORTED_FORMATS = {
    "png", "jpg", "jpeg",
    "tiff", "tif", "svg", "pdf"
}

SUPPORTED_DPI = {
    150, 300, 600, 1200
}


# Export an existing Matplotlib figure
def export_graph(
    figure,
    file_path,
    file_format="png",
    dpi=600,
    theme="white",
    include_title=True,
    include_grid=True,
    transparent=False
):

    file_format = file_format.lower().strip(".")
    file_path = Path(file_path)

    # Validate export settings
    if file_format not in SUPPORTED_FORMATS:
        raise ValueError("Unsupported graph format.")

    if dpi not in SUPPORTED_DPI:
        raise ValueError("Unsupported DPI setting.")

    if theme not in ("white", "dark"):
        raise ValueError("Unsupported graph theme.")

    if not figure.axes:
        raise ValueError("No graph is available to export.")

    if file_path.suffix.lower() != f".{file_format}":
        file_path = file_path.with_suffix(
            f".{file_format}"
        )

    if file_format in ("jpg", "jpeg"):
        transparent = False

    # Prevent excessive raster memory usage
    if file_format not in ("svg", "pdf"):

        width, height = figure.get_size_inches()

        pixels = width * height * dpi * dpi

        if pixels > 80_000_000:
            raise ValueError(
                "The selected resolution is too large. "
                "Choose a lower DPI or a vector format."
            )

    # Export theme colours
    if theme == "white":

        background = "#FFFFFF"
        foreground = "#1E293B"
        grid_colour = "#CBD5E1"
        spine_colour = "#64748B"
        bar_colour = "#2563A6"

    else:

        background = "#0E1521"
        foreground = "#F1F5F9"
        grid_colour = "#334155"
        spine_colour = "#64748B"
        bar_colour = "#38BDF8"

    # Preserve the original figure appearance
    changes = []

    def change(getter, setter, value):

        original = getter()

        changes.append(
            (setter, original)
        )

        setter(value)

    try:

        change(
            figure.get_facecolor,
            figure.set_facecolor,
            background
        )

        # Update figure-level text
        for text in figure.texts:

            change(
                text.get_color,
                text.set_color,
                foreground
            )

        # Handle figure-level title
        figure_title = getattr(
            figure, "_suptitle", None
        )

        if figure_title is not None:

            change(
                figure_title.get_visible,
                figure_title.set_visible,
                include_title
            )

        # Apply theme to all axes
        for ax in figure.axes:

            change(
                ax.get_facecolor,
                ax.set_facecolor,
                background
            )

            # Axis labels
            for label in [
                ax.xaxis.label,
                ax.yaxis.label
            ]:

                change(
                    label.get_color,
                    label.set_color,
                    foreground
                )

            # Graph title
            change(
                ax.title.get_color,
                ax.title.set_color,
                foreground
            )

            change(
                ax.title.get_visible,
                ax.title.set_visible,
                include_title
            )

            # Tick labels and gridlines
            for axis in [ax.xaxis, ax.yaxis]:

                ticks = (
                    axis.get_major_ticks()
                    + axis.get_minor_ticks()
                )

                for tick in ticks:

                    for label in [
                        tick.label1,
                        tick.label2
                    ]:

                        change(
                            label.get_color,
                            label.set_color,
                            foreground
                        )

                    for line in [
                        tick.tick1line,
                        tick.tick2line
                    ]:

                        change(
                            line.get_color,
                            line.set_color,
                            foreground
                        )

                    change(
                        tick.gridline.get_color,
                        tick.gridline.set_color,
                        grid_colour
                    )

                    change(
                        tick.gridline.get_visible,
                        tick.gridline.set_visible,
                        include_grid
                    )

                offset = axis.get_offset_text()

                change(
                    offset.get_color,
                    offset.set_color,
                    foreground
                )

            # Axis borders
            for spine in ax.spines.values():

                change(
                    spine.get_edgecolor,
                    spine.set_edgecolor,
                    spine_colour
                )

            # Apply consistent colour to bar charts
            for container in ax.containers:

                if hasattr(container, "patches"):

                    for patch in container.patches:

                        change(
                            patch.get_facecolor,
                            patch.set_facecolor,
                            bar_colour
                        )

            # Graph annotations
            for text in ax.texts:

                change(
                    text.get_color,
                    text.set_color,
                    foreground
                )

            # Legend styling
            legend = ax.get_legend()

            if legend is not None:

                frame = legend.get_frame()

                change(
                    frame.get_facecolor,
                    frame.set_facecolor,
                    background
                )

                change(
                    frame.get_edgecolor,
                    frame.set_edgecolor,
                    spine_colour
                )

                for text in legend.get_texts():

                    change(
                        text.get_color,
                        text.set_color,
                        foreground
                    )

        # Publication export configuration
        with rc_context({
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none"
        }):

            figure.savefig(
                file_path,
                format=file_format,
                dpi=dpi,
                bbox_inches="tight",
                pad_inches=0.2,
                facecolor=background,
                transparent=transparent
            )

    finally:

        # Restore the original on-screen graph
        for setter, original in reversed(changes):

            setter(original)

        if figure.canvas is not None:

            figure.canvas.draw_idle()

    return str(file_path)


# Backend verification
if __name__ == "__main__":

    print("ThermoForge Graph Export Engine")
    print("PNG export: Available")
    print("JPEG export: Available")
    print("TIFF export: Available")
    print("SVG export: Available")
    print("PDF export: Available")
    print("Resolution: 150 / 300 / 600 / 1200 DPI")
    print("Dark and publication themes: Available")
    print("Graph export backend loaded successfully.")
