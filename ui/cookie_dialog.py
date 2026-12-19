"""Warm, focused Cookie management dialog."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from .theme import apply_theme


class CookieDialog(QDialog):
    changed = pyqtSignal()

    PLATFORMS = (
        ("YouTube", "会员、地区或年龄限制内容", "youtube"),
        ("Bilibili", "大会员与高画质内容", "bilibili"),
        ("抖音", "建议使用刚导出的新鲜 Cookie", "douyin"),
    )

    def __init__(self, cookie_manager, parent=None):
        super().__init__(parent)
        self.cookie_manager = cookie_manager
        self.setWindowTitle("Cookie 与登录状态")
        self.setMinimumSize(760, 520)
        self.resize(800, 560)
        apply_theme(self)
        self._build_ui()
        self._refresh_status()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(14)

        eyebrow = QLabel("ACCOUNT ACCESS")
        eyebrow.setObjectName("Eyebrow")
        layout.addWidget(eyebrow)

        title = QLabel("Cookie 与登录状态")
        title.setObjectName("DialogTitle")
        layout.addWidget(title)

        hint = QLabel(
            "仅在会员、年龄限制或需要登录的视频中使用。选择平台后导入文件，"
            "也可以直接粘贴 Cookie 内容。"
        )
        hint.setProperty("muted", True)
        hint.setWordWrap(True)
        layout.addWidget(hint)

        privacy = QLabel("●  Cookie 只保存在当前电脑，不会随安装包发布，也不会上传到其他服务器。")
        privacy.setObjectName("PrivacyNote")
        privacy.setWordWrap(True)
        layout.addWidget(privacy)

        content_row = QHBoxLayout()
        content_row.setSpacing(12)

        self.platform_list = QListWidget()
        self.platform_list.setObjectName("PlatformList")
        self.platform_list.setFixedWidth(205)
        for name, description, key in self.PLATFORMS:
            item = QListWidgetItem(f"{name}\n{description}")
            item.setData(Qt.ItemDataRole.UserRole, key)
            item.setSizeHint(item.sizeHint().expandedTo(item.sizeHint()))
            self.platform_list.addItem(item)
        self.platform_list.setCurrentRow(0)
        self.platform_list.currentItemChanged.connect(self._refresh_status)
        content_row.addWidget(self.platform_list)

        surface = QFrame()
        surface.setObjectName("DialogSurface")
        surface_layout = QVBoxLayout(surface)
        surface_layout.setContentsMargins(16, 14, 16, 14)
        surface_layout.setSpacing(10)

        status_row = QHBoxLayout()
        platform_title = QLabel("粘贴或导入 Cookie")
        platform_title.setObjectName("SectionTitle")
        status_row.addWidget(platform_title)
        status_row.addStretch()
        self.status_label = QLabel()
        self.status_label.setObjectName("StatusChip")
        status_row.addWidget(self.status_label)
        surface_layout.addLayout(status_row)

        self.cookie_edit = QTextEdit()
        self.cookie_edit.setPlaceholderText(
            "粘贴 Netscape cookies.txt 内容，或浏览器插件导出的 JSON 数组…"
        )
        surface_layout.addWidget(self.cookie_edit, 1)

        tip = QLabel("抖音 Cookie 更新较频繁；解析提示 Cookie 失效时，重新从已登录浏览器导出即可。")
        tip.setProperty("muted", True)
        tip.setWordWrap(True)
        surface_layout.addWidget(tip)
        content_row.addWidget(surface, 1)
        layout.addLayout(content_row, 1)

        action_row = QHBoxLayout()
        import_btn = QPushButton("从文件导入")
        import_btn.setProperty("secondary", True)
        import_btn.clicked.connect(self._import_file)
        action_row.addWidget(import_btn)

        delete_btn = QPushButton("删除当前 Cookie")
        delete_btn.setProperty("danger", True)
        delete_btn.clicked.connect(self._delete_cookie)
        action_row.addWidget(delete_btn)
        action_row.addStretch()

        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        action_row.addWidget(close_btn)

        save_btn = QPushButton("保存 Cookie")
        save_btn.setProperty("primary", True)
        save_btn.clicked.connect(self._save_text)
        action_row.addWidget(save_btn)
        layout.addLayout(action_row)

    def _platform_key(self) -> str:
        item = self.platform_list.currentItem()
        return str(item.data(Qt.ItemDataRole.UserRole)) if item else "youtube"

    def _refresh_status(self, *_args) -> None:
        key = self._platform_key()
        status = self.cookie_manager.get_all_cookies_status().get(key, {})
        if status.get("valid"):
            self.status_label.setText("已加载")
            self.status_label.setProperty("warning", False)
        elif status.get("exists"):
            self.status_label.setText("格式可能无效")
            self.status_label.setProperty("warning", True)
        else:
            self.status_label.setText("未加载")
            self.status_label.setProperty("warning", True)
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)

    def _import_file(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择 Cookie 文件",
            "",
            "Cookie 文件 (*.txt *.json);;所有文件 (*.*)",
        )
        if not file_path:
            return
        if self.cookie_manager.import_from_file(self._platform_key(), file_path):
            self.cookie_edit.clear()
            self._refresh_status()
            self.changed.emit()
            QMessageBox.information(self, "导入成功", "Cookie 已安全保存到本机。")
        else:
            QMessageBox.warning(self, "导入失败", "无法识别该 Cookie 文件，请检查格式。")

    def _save_text(self) -> None:
        content = self.cookie_edit.toPlainText().strip()
        if not content:
            QMessageBox.information(self, "尚未填写", "请先粘贴 Cookie 内容。")
            return
        if self.cookie_manager.import_from_text(self._platform_key(), content):
            self.cookie_edit.clear()
            self._refresh_status()
            self.changed.emit()
            QMessageBox.information(self, "保存成功", "Cookie 已安全保存到本机。")
        else:
            QMessageBox.warning(self, "保存失败", "Cookie 内容为空或格式无法识别。")

    def _delete_cookie(self) -> None:
        reply = QMessageBox.question(
            self,
            "删除 Cookie",
            "确定删除当前平台保存在本机的 Cookie 吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        if self.cookie_manager.delete_cookie(self._platform_key()):
            self.cookie_edit.clear()
            self._refresh_status()
            self.changed.emit()