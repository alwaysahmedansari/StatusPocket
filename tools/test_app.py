import tempfile
import unittest
from pathlib import Path
from app_patch import patch, BASE, THEME, TOOLS, STRINGS, GRADLE, MANIFEST

class PatchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        files = {
            'LICENSE': 'MIT License\nCopyright (c) 2026 ridhozahran\n',
            GRADLE: 'namespace = "com.statussaver.app"\napplicationId = "com.statussaver.app"\n',
            MANIFEST: '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application android:allowBackup="true" /></manifest>',
            THEME: 'dynamicColor: Boolean = true,\n' + '\n'.join('Color(0xFF'+c+')' for c in ['006C51','89F8D0','002116','4C6358','CEE9DA','092017','3F6374','C2E8FD','001F2A','FBFDF9','191C1A','DBE5DD','404943','707973','6CDBB5','003829','00513C','B3CCBE','1E352B','354B41','A7CCE0','0A3445','264B5C','E1E3DF','BFC9C2','8A938C']),
            TOOLS: 'import androidx.compose.ui.platform.LocalClipboardManager\n    val clipboardManager = LocalClipboardManager.current\n        ElevatedCard(\n            shape = RoundedCornerShape(20.dp),\n            modifier = Modifier.fillMaxWidth()\n        ) {\n',
        }
        for p in STRINGS:
            files[p] = '<resources>\n    <string name="app_name">Status Saver</string>\n</resources>\n'
        for p,v in files.items():
            f=self.root/p; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(v,encoding='utf-8')
    def read(self,p): return (self.root/p).read_text(encoding='utf-8')
    def test_distinct_app_and_original_namespace(self):
        patch(self.root)
        self.assertIn('applicationId = "com.ahmedansari.statuspocket"', self.read(GRADLE))
        self.assertIn('namespace = "com.statussaver.app"', self.read(GRADLE))
    def test_new_theme(self):
        patch(self.root)
        self.assertIn('Color(0xFF2456D6)', self.read(THEME))
        self.assertIn('dynamicColor: Boolean = false', self.read(THEME))
        self.assertNotIn('Color(0xFF006C51)', self.read(THEME))
    def test_settings_only_not_notification_collection(self):
        patch(self.root)
        self.assertIn('Settings.ACTION_APP_NOTIFICATION_SETTINGS', self.read(TOOLS))
        self.assertIn('Settings.EXTRA_APP_PACKAGE', self.read(TOOLS))
        self.assertNotIn('Settings.ACTION_NOTIFICATION_SETTINGS', self.read(TOOLS))
        self.assertNotIn('NotificationListenerService', self.read(TOOLS)+self.read(MANIFEST))
        self.assertNotIn('android.permission.INTERNET', self.read(MANIFEST))
        self.assertIn('android:allowBackup="false"', self.read(MANIFEST))
    def test_both_localizations_and_credit(self):
        before=self.read('LICENSE'); patch(self.root)
        for p in STRINGS:
            self.assertIn('>StatusPocket</string>',self.read(p))
            self.assertIn('PBhadoo/WASSaver-Android',self.read(p))
        self.assertEqual(before,self.read('LICENSE'))
    def test_patch_fails_closed_on_changed_anchor(self):
        f=self.root/GRADLE; f.write_text('unexpected',encoding='utf-8')
        old=self.read(THEME)
        with self.assertRaises(ValueError): patch(self.root)
        self.assertEqual(old,self.read(THEME))
    def test_repeat_is_rejected_without_changes(self):
        patch(self.root); old=self.read(TOOLS)
        with self.assertRaises(ValueError): patch(self.root)
        self.assertEqual(old,self.read(TOOLS))

if __name__ == '__main__': unittest.main()
