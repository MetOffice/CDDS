# (C) British Crown Copyright 2026, Met Office.
# Please see LICENSE.md for license details.
import os
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipIf

import cdds

PROCESSING_WORKFLOW = Path(cdds.__file__).parent / 'workflows' / 'processing'
WORKFLOW_NAMES = [('cdds_a', '/requests/a.cfg'), ('cdds_UKESM1-0-LL_b', '/requests/b.cfg')]


@skipIf(shutil.which('cylc') is None, 'cylc is not available')
class TestProcessingWorkflow(TestCase):

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.workflow = Path(self.tmp.name) / 'processing'
        shutil.copytree(PROCESSING_WORKFLOW, self.workflow)
        conf_file = self.workflow / 'rose-suite.conf'
        conf_file.write_text(
            re.sub(r'^WORKFLOW_NAMES=.*$', f'WORKFLOW_NAMES={WORKFLOW_NAMES}', conf_file.read_text(), flags=re.M))
        self.env = dict(os.environ, CDDS_DEVELOPMENT='false', CDDS_VERSION='0.0.0')

    def tearDown(self):
        self.tmp.cleanup()

    def cylc(self, *args):
        return subprocess.run(['cylc', *args, str(self.workflow)], env=self.env, capture_output=True, text=True)

    def test_validates(self):
        result = self.cylc('validate')

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_each_package_completes_on_its_own_poller_output(self):
        result = self.cylc('graph', '--reference')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('edge "1/poller" "1/cdds_complete_cdds_a"', result.stdout)
        self.assertIn('edge "1/poller" "1/cdds_complete_cdds_UKESM1-0-LL_b"', result.stdout)
