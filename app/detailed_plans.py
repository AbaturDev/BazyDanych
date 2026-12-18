import os
import subprocess

PLANS_SCRIPT = 'sqlplus -L -s "system/$ORACLE_PASSWORD@localhost/FREEPDB1" @/scripts/plany/zbierz_plany.sql'


class DetailedPlans:
    def __init__(self, config):
        self.config = config

    def collect(self, index_set):
        print("  collecting detailed plans (a few minutes)...", flush=True)
        command = ["docker", "exec", self.config.container_name, "bash", "-c", PLANS_SCRIPT]
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception(f"Plan collection failed:\n{result.stdout}\n{result.stderr}")
        folder = os.path.join("db", "scripts", "plany", "wyniki")
        target = os.path.join(folder, f"plany_{index_set}.txt")
        os.replace(os.path.join(folder, "plany.txt"), target)
        print(f"Plans saved to {target}")
