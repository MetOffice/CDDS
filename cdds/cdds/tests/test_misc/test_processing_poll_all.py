# (C) British Crown Copyright 2026, Met Office.
# Please see LICENSE.md for license details.
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import cdds

POLL_ALL = Path(cdds.__file__).parent / 'workflows' / 'processing' / 'bin' / 'poll-all'
UUID = 'current-run-uuid'

# Records each call, and succeeds for `workflow-state` only if the queried workflow is in COMPLETE.
FAKE_CYLC = """#!/bin/bash
echo "$*" >> "${CYLC_CALLS}"
if [[ "$1" == "workflow-state" ]]; then
    for workflow in ${COMPLETE}; do
        [[ "$3" == "${workflow}//"* ]] && exit 0
    done
    exit 1
fi
"""


class TestPollAll(TestCase):

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.share_dir = self.root / 'share'
        bin_dir = self.root / 'bin'
        bin_dir.mkdir()
        fake_cylc = bin_dir / 'cylc'
        fake_cylc.write_text(FAKE_CYLC)
        fake_cylc.chmod(0o755)
        self.calls_file = self.root / 'calls'
        self.calls_file.touch()
        self.env = dict(
            os.environ,
            PATH=f"{bin_dir}:{os.environ['PATH']}",
            CYLC_CALLS=str(self.calls_file),
            CYLC_WORKFLOW_SHARE_DIR=str(self.share_dir),
            CYLC_WORKFLOW_UUID=UUID,
            CYLC_WORKFLOW_ID='processing',
            CYLC_TASK_JOB='1/poller/01',
            COMPLETE='',
        )

    def tearDown(self):
        self.tmp.cleanup()

    def submit(self, workflow, uuid=UUID):
        (self.share_dir / workflow).mkdir(parents=True, exist_ok=True)
        (self.share_dir / workflow / 'conversion_workflow_submitted').write_text(f'{uuid}\n')

    def run_poll_all(self, *workflows, complete=()):
        self.env['COMPLETE'] = ' '.join(complete)
        return subprocess.run([str(POLL_ALL), *workflows], env=self.env, capture_output=True, text=True)

    def calls(self):
        return self.calls_file.read_text().splitlines()

    def test_only_polls_workflows_submitted_by_this_run(self):
        self.submit('cdds_a')
        self.submit('cdds_b', uuid='previous-run-uuid')

        result = self.run_poll_all('cdds_a', 'cdds_b', 'cdds_c', complete=['cdds_a', 'cdds_b', 'cdds_c'])

        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.calls(), [
            'workflow-state --max-polls=1 cdds_a//*/workflow_complete:succeeded',
            'message -- processing 1/poller/01 cdds_a',
        ])

    def test_succeeds_once_all_complete_without_repolling(self):
        self.submit('cdds_a')
        self.submit('cdds_b')

        first = self.run_poll_all('cdds_a', 'cdds_b', complete=['cdds_a'])
        self.calls_file.write_text('')
        second = self.run_poll_all('cdds_a', 'cdds_b', complete=['cdds_a', 'cdds_b'])

        self.assertEqual(first.returncode, 1)
        self.assertEqual(second.returncode, 0)
        self.assertEqual(self.calls(), [
            'workflow-state --max-polls=1 cdds_b//*/workflow_complete:succeeded',
            'message -- processing 1/poller/01 cdds_b',
        ])

    def test_fails_when_256_workflows_incomplete(self):
        workflows = [f'cdds_{i}' for i in range(256)]

        result = self.run_poll_all(*workflows)

        self.assertEqual(result.returncode, 1)
