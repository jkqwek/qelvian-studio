from ui.styles.colors import Colors


def apply_theme(app):
    app.setStyle("Fusion")

    app.setStyleSheet(f"""
        /* Main window */

        QMainWindow {{
            background-color: {Colors.BACKGROUND};
        }}

        QWidget {{
            color: {Colors.TEXT};
            font-family: "Segoe UI";
            font-size: 13px;
            border: none;
            outline: none;
        }}

        /* Labels */

        QLabel {{
            background-color: transparent;
            color: {Colors.TEXT};
            border: none;
            padding: 0;
        }}

        /* Frames */

        QFrame {{
            border: none;
            outline: none;
        }}

        /* Buttons */

        QPushButton {{
            background-color: {Colors.SURFACE};
            color: {Colors.TEXT};
            border: 1px solid transparent;
            border-radius: 9px;
            padding: 9px 14px;
            font-weight: 500;
        }}

        QPushButton:hover {{
            background-color: {Colors.SURFACE_HOVER};
            border-color: {Colors.BORDER};
        }}

        QPushButton:pressed {{
            background-color: {Colors.SURFACE_ACTIVE};
        }}

        QPushButton:disabled {{
            color: {Colors.TEXT_MUTED};
        }}

        /* Input fields */

        QLineEdit {{
            background-color: {Colors.SURFACE};
            color: {Colors.TEXT};
            border: 1px solid {Colors.BORDER};
            border-radius: 9px;
            padding: 10px 12px;
            selection-background-color: {Colors.ACCENT};
        }}

        QLineEdit:focus {{
            border: 1px solid {Colors.ACCENT};
        }}

        /* Scroll areas */

        QScrollArea {{
            background: transparent;
            border: none;
        }}

        QScrollArea > QWidget > QWidget {{
            background: transparent;
        }}

        /* Scrollbar */

        QScrollBar:vertical {{
            background: transparent;
            width: 7px;
            margin: 3px;
        }}

        QScrollBar::handle:vertical {{
            background: {Colors.BORDER};
            border-radius: 3px;
            min-height: 25px;
        }}

        QScrollBar::handle:vertical:hover {{
            background: {Colors.ACCENT};
        }}

        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {{
            height: 0;
        }}

        /* Tooltips */

        QToolTip {{
            background-color: {Colors.SURFACE};
            color: {Colors.TEXT};
            border: 1px solid {Colors.BORDER};
            padding: 7px 10px;
            border-radius: 6px;
        }}
    """)