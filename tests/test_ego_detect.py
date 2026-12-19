"""Run with python3 -m unittest discover -s tests."""
import pathlib
import plistlib
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] /
                       'skills/ego-background-setup/scripts'))
import detect


class Detection(unittest.TestCase):
    def test_mac(self):
        data = {'LSHandlers': [{'LSHandlerURLScheme': s,
                                'LSHandlerRoleAll': 'com.tab-browser.tabbit'}
                               for s in ('http','https')]}
        with patch('subprocess.check_output', return_value=plistlib.dumps(data)):
            result = detect.detect('Darwin','arm64', {'CODEX_SESSION_ID':'secret'},
                                   detect.read_handlers('Darwin'))
        self.assertEqual(result['browser_hint'], 'Tabbit')
        self.assertEqual(result['agent_hints'], ['Codex'])
        self.assertNotIn('secret', str(result))

    def test_windows(self):
        reg = MagicMock()
        reg.QueryValueEx.return_value = ('MSEdgeHTM', 1)
        with patch.dict(sys.modules, winreg=reg):
            rows = detect.read_handlers('Windows')
        self.assertEqual(reg.OpenKey.call_count, 2)
        for call, scheme in zip(reg.OpenKey.call_args_list, ['http','https']):
            self.assertEqual(call.args[1], r'Software\Microsoft\Windows\Shell\Associations\UrlAssociations' +
                             '\\' + scheme + r'\UserChoice')
        self.assertEqual(detect.detect('Windows','AMD64',{},rows)['browser_hint'], 'Edge')

    def test_linux(self):
        with patch('shutil.which',return_value='xdg-mime'), patch(
                'subprocess.check_output',return_value=b'firefox.desktop\n'):
            rows = detect.read_handlers('Linux')
        self.assertEqual(detect.detect('Linux','x86_64',{},rows)['browser_hint'], 'Firefox')

    def test_no_guess(self):
        for rows in [[], [('http','ChromeHTML')],
                     [('http','ChromeHTML'),('https','MSEdgeHTM')],
                     [('http','ChromeHTML'),('https','ChromeHTML'),('https','MSEdgeHTM')],
                     [('http','ChromeHTML.fake?'),('https','ChromeHTML.fake?')]]:
            result = detect.detect('Darwin','arm64',{'CODEX_HOME':'path','CLAUDECODE':'0'},rows)
            self.assertIsNone(result['browser_hint'])
            self.assertEqual(result['agent_hints'], [])

    def test_nested_and_remote(self):
        env = dict(CLAUDECODE='1', TERM_PROGRAM='cursor', SSH_CONNECTION='private')
        result = detect.detect('Linux','arm64',env,[])
        self.assertTrue(result['check_host'])
        self.assertCountEqual(result['agent_hints'], ['Claude Code','Cursor'])
        self.assertNotIn('private',str(result))

    def test_session_hints(self):
        for key, expected in [('CODEX_THREAD_ID','Codex'),('CLAUDECODE','Claude Code'),
                              ('CURSOR_AGENT','Cursor'),('OPENCODE','OpenCode'),
                              ('OPENCLAW_AGENT_ID','OpenClaw'),('WORKBUDDY_SESSION_ID','WorkBuddy'),
                              ('HERMES_SESSION_ID','Hermes Agent'),
                              ('DEEPSEEK_HARNESS_SESSION_ID','DeepSeek Harness')]:
            with self.subTest(key=key):
                self.assertEqual(detect.detect('Windows','AMD64',{key:'1'},[])['agent_hints'],[expected])
