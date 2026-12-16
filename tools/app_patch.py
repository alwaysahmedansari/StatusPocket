"""Apply a narrowly scoped, fail-closed StatusPocket overlay to pinned MIT upstream."""
import argparse
import re
from pathlib import Path
from xml.sax.saxutils import escape

BASE = 'app/src/main/java/com/statussaver/app/'
THEME = BASE + 'ui/theme/Theme.kt'
TOOLS = BASE + 'ui/ToolsScreen.kt'
STRINGS = ['app/src/main/res/values/strings.xml', 'app/src/main/res/values-in/strings.xml']
GRADLE = 'app/build.gradle.kts'
MANIFEST = 'app/src/main/AndroidManifest.xml'
PALETTE = dict(zip('006C51 89F8D0 002116 4C6358 CEE9DA 092017 3F6374 C2E8FD 001F2A FBFDF9 191C1A DBE5DD 404943 707973 6CDBB5 003829 00513C B3CCBE 1E352B 354B41 A7CCE0 0A3445 264B5C E1E3DF BFC9C2 8A938C'.split(), '2456D6 DCE5FF 00184B 535F78 DDE5F8 101B30 65558F EADDFF 211047 F8FAFF 181C27 E3E7F0 424754 747986 AEC6FF 002B70 1745A0 BDC7DE 273148 3E4961 D1BCFF 36275E 4D3D75 E1E5F1 C4C8D5 8E94A3'.split()))
CARD_ANCHOR = '        ElevatedCard(\n            shape = RoundedCornerShape(20.dp),\n            modifier = Modifier.fillMaxWidth()\n        ) {'
CARD = '''        OutlinedCard(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(20.dp)) {
            Column(modifier = Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text(stringResource(R.string.pocket_history_title), style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                Text(stringResource(R.string.pocket_history_desc), style = MaterialTheme.typography.bodyMedium)
                FilledTonalButton(onClick = {
                    try {
                        pocketContext.startActivity(android.content.Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(android.provider.Settings.EXTRA_APP_PACKAGE,pocketContext.packageName))
                    } catch (_: android.content.ActivityNotFoundException) {
                        try {
                            pocketContext.startActivity(android.content.Intent(android.provider.Settings.ACTION_SETTINGS))
                        } catch (_: android.content.ActivityNotFoundException) {
                            onShowMessage(R.string.pocket_history_unavailable)
                        }
                    } catch (_: SecurityException) {
                        onShowMessage(R.string.pocket_history_unavailable)
                    }
                }) { Text(stringResource(R.string.pocket_history_open)) }
            }
        }
        OutlinedCard(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(20.dp)) {
            Column(modifier = Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(stringResource(R.string.pocket_credit_title), style = MaterialTheme.typography.titleMedium)
                Text(stringResource(R.string.pocket_credit_body), style = MaterialTheme.typography.bodySmall)
            }
        }
'''
LOCALIZED = [
    dict(pocket_history_title='Notification history',pocket_history_desc='On supported phones, open Android Settings, then Notifications and Notification history. Enable it yourself if desired. StatusPocket does not record messages or recover deleted chats.',pocket_history_open='Open notification settings',pocket_history_unavailable='Open notification settings manually.',pocket_credit_title='Credits',pocket_credit_body='Based on ridhozahrann/StatusSaver (MIT). Feature inspiration: PBhadoo/WASSaver-Android; no code copied from that project.'),
    dict(pocket_history_title='Riwayat notifikasi',pocket_history_desc='Pada ponsel yang mendukungnya, buka Pengaturan Android, lalu Notifikasi dan Riwayat notifikasi. Aktifkan sendiri jika diinginkan. StatusPocket tidak merekam pesan atau memulihkan chat yang dihapus.',pocket_history_open='Buka pengaturan notifikasi',pocket_history_unavailable='Buka pengaturan notifikasi secara manual.',pocket_credit_title='Kredit',pocket_credit_body='Berdasarkan ridhozahrann/StatusSaver (MIT). Inspirasi fitur: PBhadoo/WASSaver-Android; tidak ada kode yang disalin dari proyek tersebut.')
]

def replace_once(text,old,new):
    if text.count(old)!=1:
        raise ValueError(f'Expected exactly one anchor: {old[:120]!r}')
    return text.replace(old,new,1)

def patch(root):
    root=Path(root).resolve()
    license_text=(root/'LICENSE').read_text(encoding='utf-8')
    if 'MIT License' not in license_text or 'ridhozahran' not in license_text:
        raise ValueError('Expected original MIT license')
    changes={}
    def read(path):
        return (root/path).read_text(encoding='utf-8')
    changes[GRADLE]=replace_once(read(GRADLE),'applicationId = "com.statussaver.app"','applicationId = "com.ahmedansari.statuspocket"')
    changes[MANIFEST]=replace_once(read(MANIFEST),'android:allowBackup="true"','android:allowBackup="false"')
    theme=replace_once(read(THEME),'dynamicColor: Boolean = true,','dynamicColor: Boolean = false,')
    for color in PALETTE:
        if f'Color(0xFF{color})' not in theme: raise ValueError(f'Missing original palette color {color}')
    changes[THEME]=re.sub(r'Color\(0xFF([0-9A-F]{6})\)',lambda m:'Color(0xFF'+PALETTE.get(m[1],m[1])+')',theme)
    tools=replace_once(read(TOOLS),'import androidx.compose.ui.platform.LocalClipboardManager','import androidx.compose.ui.platform.LocalClipboardManager\nimport androidx.compose.ui.platform.LocalContext')
    tools=replace_once(tools,'    val clipboardManager = LocalClipboardManager.current','    val clipboardManager = LocalClipboardManager.current\n    val pocketContext = LocalContext.current')
    changes[TOOLS]=replace_once(tools,CARD_ANCHOR,CARD+CARD_ANCHOR)
    for path, labels in zip(STRINGS,LOCALIZED):
        s=replace_once(read(path),'<string name="app_name">Status Saver</string>','<string name="app_name">StatusPocket</string>')
        extra=''.join(f'    <string name="{k}">{escape(v)}</string>\n' for k,v in labels.items())
        changes[path]=replace_once(s,'</resources>',extra+'</resources>')
    # All anchors are validated before writing any file.
    for path,data in changes.items():
        (root/path).write_text(data,encoding='utf-8')
    return tuple(changes)

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('root',type=Path)
    args=parser.parse_args()
    for file in patch(args.root): print('Patched',file)
