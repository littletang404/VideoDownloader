"""Warm cream-and-cocoa visual system for the desktop UI."""

APP_STYLE = """
QMainWindow, QDialog {
    background: #F4EDDF;
}
QWidget {
    color: #4A3023;
    font-family: "Microsoft YaHei UI", "Segoe UI";
    font-size: 13px;
}
QWidget#Root {
    background: #F4EDDF;
}
QFrame#HeaderBar {
    background: transparent;
    border: none;
}
QLabel#BrandMark {
    min-width: 42px;
    min-height: 42px;
    max-width: 42px;
    max-height: 42px;
    background: #633719;
    color: #FFF9EE;
    border-radius: 21px;
    font-size: 21px;
    font-weight: 800;
}
QLabel#AppTitle {
    font-size: 22px;
    font-weight: 800;
    color: #3E281D;
}
QLabel#AppSubtitle, QLabel[muted="true"] {
    color: #917768;
}
QLabel#Eyebrow {
    color: #A66C42;
    font-size: 11px;
    font-weight: 800;
}
QLabel#SectionTitle {
    font-size: 16px;
    font-weight: 800;
    color: #442B1F;
}
QLabel#HeroTitle {
    font-size: 21px;
    font-weight: 800;
    color: #3E281D;
}
QLabel#DialogTitle {
    font-size: 24px;
    font-weight: 800;
    color: #3E281D;
}
QLabel#PlatformBadge {
    background: #F0DFC7;
    color: #704425;
    border: 1px solid #DFC39E;
    border-radius: 10px;
    padding: 3px 9px;
    font-size: 11px;
    font-weight: 800;
}
QLabel#StatusChip {
    background: #E6F0DE;
    color: #49653D;
    border: 1px solid #C7D8BC;
    border-radius: 10px;
    padding: 3px 9px;
    font-size: 11px;
    font-weight: 700;
}
QLabel#StatusChip[warning="true"] {
    background: #F8E7C6;
    color: #895719;
    border-color: #E9CC93;
}
QLabel#StateChip {
    background: #EFE3D2;
    color: #7B5236;
    border: 1px solid #E2CEB3;
    border-radius: 10px;
    padding: 3px 9px;
    font-size: 11px;
    font-weight: 700;
}
QLabel#StateChip[state="loading"] {
    background: #FBE9C6;
    color: #8B5A16;
    border-color: #E9CA8F;
}
QLabel#StateChip[state="ready"] {
    background: #E6F0DE;
    color: #49653D;
    border-color: #C7D8BC;
}
QLabel#StateChip[state="error"] {
    background: #F7DDD5;
    color: #984B3B;
    border-color: #E9BDB2;
}
QLabel#EmptyIcon {
    color: #A9856C;
    font-size: 28px;
    font-weight: 800;
}
QLabel#StepNumber {
    min-width: 26px;
    min-height: 26px;
    max-width: 26px;
    max-height: 26px;
    background: #6B3C20;
    color: #FFF9EE;
    border-radius: 13px;
    font-size: 11px;
    font-weight: 800;
}
QLabel#StepTitle {
    color: #4B3022;
    font-weight: 800;
}
QLabel#StepCaption {
    color: #9A806F;
    font-size: 11px;
}
QLabel#InlineNotice {
    background: #FFF0E9;
    color: #874536;
    border: 1px solid #E7B8AA;
    border-radius: 10px;
    padding: 10px 12px;
}
QLabel#PrivacyNote {
    background: #F3E5D2;
    color: #795B48;
    border: 1px solid #E4CFB2;
    border-radius: 10px;
    padding: 10px 12px;
}
QFrame#Card, QFrame#DialogSurface {
    background: #FFFBF3;
    border: 1px solid #DDCDBA;
    border-radius: 18px;
}
QFrame#HeroCard {
    background: #FFF9ED;
    border: 1px solid #DCC6A9;
    border-radius: 22px;
}
QFrame#SoftCard, QFrame#Inset {
    background: #F7EDDE;
    border: 1px solid #E5D4BF;
    border-radius: 13px;
}
QFrame#PreviewArt, QLabel#PreviewArt {
    background: #EFE1CF;
    border: 1px solid #DDC8AE;
    border-radius: 14px;
}
QFrame#Separator {
    background: #E4D5C2;
    border: none;
    max-height: 1px;
}
QLineEdit, QTextEdit, QComboBox, QSpinBox {
    background: #FFFDF8;
    color: #422B20;
    border: 1px solid #D8C6B1;
    border-radius: 10px;
    padding: 9px 11px;
    selection-background-color: #A86A3D;
    selection-color: #FFF9EF;
}
QLineEdit {
    min-height: 24px;
}
QLineEdit#HeroInput {
    min-height: 32px;
    padding: 10px 14px;
    border-radius: 13px;
    font-size: 14px;
}
QTextEdit {
    padding: 12px;
}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1px solid #9B6037;
    background: #FFFFFF;
}
QLineEdit:disabled, QTextEdit:disabled, QComboBox:disabled {
    background: #F1E9DD;
    color: #A08B7E;
    border-color: #E0D4C5;
}
QComboBox {
    min-height: 24px;
    padding-right: 30px;
}
QComboBox::drop-down {
    border: none;
    width: 30px;
}
QComboBox QAbstractItemView {
    background: #FFFBF3;
    color: #4A3023;
    border: 1px solid #D8C6B1;
    selection-background-color: #E9D4BA;
    selection-color: #4A3023;
    padding: 5px;
}
QPushButton {
    min-height: 22px;
    background: #F4E8D8;
    color: #563723;
    border: 1px solid #D8C3A9;
    border-radius: 10px;
    padding: 8px 15px;
    font-weight: 700;
}
QPushButton:hover {
    background: #EEDDC7;
    border-color: #C9AA88;
}
QPushButton:pressed {
    background: #E4CFB5;
}
QPushButton:disabled {
    background: #EEE7DC;
    color: #B2A69C;
    border-color: #E1D8CC;
}
QPushButton[primary="true"] {
    background: #67391E;
    color: #FFF9EE;
    border-color: #67391E;
}
QPushButton[primary="true"]:hover {
    background: #7A4829;
    border-color: #7A4829;
}
QPushButton[primary="true"]:pressed {
    background: #56301B;
}
QPushButton[secondary="true"] {
    background: #E8CDAA;
    color: #58351F;
    border-color: #D8B98F;
}
QPushButton[danger="true"] {
    color: #A04C3D;
    border-color: #E2B6AA;
    background: #FFF0EB;
}
QPushButton[compact="true"] {
    min-height: 18px;
    padding: 5px 10px;
}
QPushButton[flat="true"], QPushButton#NavButton {
    background: transparent;
    border-color: transparent;
    color: #765947;
}
QPushButton[flat="true"]:hover, QPushButton#NavButton:hover {
    background: #EADCCB;
    color: #472D20;
}
QTableWidget {
    background: transparent;
    alternate-background-color: #FCF6ED;
    border: none;
    gridline-color: transparent;
    outline: none;
}
QTableWidget::item {
    color: #513729;
    padding: 8px;
    border-bottom: 1px solid #E7D9C8;
}
QTableWidget::item:selected {
    background: #F0DFC9;
    color: #3F291E;
}
QHeaderView::section {
    background: #F6EBDD;
    color: #8B6E5B;
    border: none;
    border-bottom: 1px solid #DDCDBA;
    padding: 9px;
    font-weight: 700;
}
QProgressBar {
    background: #E9DDD0;
    color: #FFF9EE;
    border: none;
    border-radius: 7px;
    min-height: 14px;
    text-align: center;
    font-size: 10px;
    font-weight: 700;
}
QProgressBar::chunk {
    background: #A8693E;
    border-radius: 7px;
}
QTabWidget::pane {
    border: 1px solid #DDCDBA;
    border-radius: 14px;
    background: #FFFBF3;
    top: -1px;
}
QTabBar::tab {
    background: transparent;
    color: #987B68;
    padding: 10px 20px;
    border-bottom: 2px solid transparent;
    font-weight: 700;
}
QTabBar::tab:selected {
    color: #56351F;
    border-bottom: 2px solid #8C5430;
}
QGroupBox {
    background: #FFFDF8;
    border: 1px solid #E0D0BD;
    border-radius: 13px;
    margin-top: 13px;
    padding: 17px 14px 13px 14px;
    font-weight: 800;
    color: #553624;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 7px;
    background: #FFFBF3;
}
QRadioButton, QCheckBox {
    color: #604331;
    spacing: 7px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
}
QListWidget#PlatformList {
    background: #F5E8D7;
    border: 1px solid #E0CCB2;
    border-radius: 13px;
    padding: 6px;
    outline: none;
}
QListWidget#PlatformList::item {
    color: #71533F;
    border-radius: 9px;
    padding: 12px 10px;
    margin: 2px;
}
QListWidget#PlatformList::item:selected {
    background: #6A3C21;
    color: #FFF9EF;
}
QStatusBar {
    background: #F4EDDF;
    color: #8A7161;
    border-top: 1px solid #DED0BF;
}
QScrollArea {
    border: none;
    background: transparent;
}
QScrollBar:vertical {
    width: 10px;
    background: transparent;
}
QScrollBar::handle:vertical {
    background: #CDB9A3;
    border-radius: 5px;
    min-height: 30px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QToolTip {
    background: #4D3224;
    color: #FFF9EF;
    border: 1px solid #4D3224;
    padding: 6px;
}
QMessageBox {
    background: #FFF9EF;
}
"""


def apply_theme(widget) -> None:
    widget.setStyleSheet(APP_STYLE)