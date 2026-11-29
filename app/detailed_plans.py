import subprocess

PLANS_SCRIPT = 'sqlplus -L -s "system/$ORACLE_PASSWORD@localhost/FREEPDB1" @/scripts/plany/zbierz_plany.sql'


class DetailedPlans:
    def __init__(self, config):
        self.config = config

    def collect(self):
        print("  collecting detailed plans (a few minutes)...", flush=True)
        command = ["docker", "exec", self.config.container_name, "bash", "-c", PLANS_SCRIPT]
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception(f"Plan collection failed:\n{result.stdout}\n{result.stderr}")
        print("Plans saved to db/scripts/plany/wyniki/plany.txt")
