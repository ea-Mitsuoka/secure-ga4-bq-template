import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[2]
WORKFLOWS = ROOT / ".github/workflows"
ENVS = ROOT / "infra/envs"
EXACT_VERSION = re.compile(r"^\d+\.\d+\.\d+$")


class TerraformPinTest(unittest.TestCase):
    def test_every_setup_terraform_step_pins_the_cli_version(self):
        steps = 0
        for workflow in sorted(WORKFLOWS.glob("*.yml")):
            lines = workflow.read_text(encoding="utf-8").splitlines()
            for index, line in enumerate(lines):
                if "uses: hashicorp/setup-terraform@" not in line:
                    continue
                steps += 1
                step = "\n".join(lines[index : index + 5])
                match = re.search(r'terraform_version: "([^"]+)"', step)
                self.assertIsNotNone(match, f"{workflow.name}:{index + 1}")
                self.assertRegex(match.group(1), EXACT_VERSION)
        self.assertGreater(steps, 0)

    def test_every_env_pins_the_provider_and_commits_its_lock_file(self):
        envs = sorted(path.parent for path in ENVS.glob("*/versions.tf"))
        self.assertTrue(envs)
        for env in envs:
            versions = (env / "versions.tf").read_text(encoding="utf-8")
            pinned = re.findall(r'^\s+version\s*=\s*"([^"]+)"', versions, re.MULTILINE)
            self.assertTrue(pinned, env.name)
            for version in pinned:
                self.assertRegex(version, EXACT_VERSION, env.name)
            self.assertRegex(versions, r'required_version = ">= [\d.]+, <= [\d.]+"')
            lock = (env / ".terraform.lock.hcl").read_text(encoding="utf-8")
            for version in pinned:
                self.assertIn(f'version     = "{version}"', lock, env.name)
            self.assertIn('"zh:', lock, env.name)

    def test_lock_files_are_tracked_and_never_rewritten_by_init(self):
        ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertNotIn(".terraform.lock.hcl", [line.strip() for line in ignored])
        taskfile = (ROOT / "Taskfile.yml").read_text(encoding="utf-8")
        inits = [line for line in taskfile.splitlines() if "terraform init" in line]
        self.assertTrue(inits)
        for line in inits:
            self.assertIn("-lockfile=readonly", line)
            self.assertNotIn("-upgrade", line)


if __name__ == "__main__":
    unittest.main()
