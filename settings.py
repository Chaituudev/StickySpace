
import sys
import winreg
from pathlib import Path
from subprocess import list2cmdline


APP_NAME = "StickySpace"

REGISTRY_PATH = (
    r"Software\Microsoft\Windows\CurrentVersion\Run"
)

REGISTRY_VALUE = "StickySpace"


class WindowsStartup:

    @staticmethod
    def get_startup_command():

        # Running as a packaged EXE
        if getattr(sys, "frozen", False):
            return f'"{sys.executable}"'

        # Running from Python source
        python_exe = str(Path(sys.executable).resolve())
        main_script = str(Path(sys.argv[0]).resolve())

        return list2cmdline([
            python_exe,
            main_script
        ])

    @staticmethod
    def is_enabled():

        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                REGISTRY_PATH,
                0,
                winreg.KEY_READ
            ) as key:

                value, _ = winreg.QueryValueEx(
                    key,
                    REGISTRY_VALUE
                )

                return bool(value)

        except FileNotFoundError:
            return False

        except OSError as error:
            print("Startup check failed:", error)
            return False

    @staticmethod
    def enable():

        try:
            command = WindowsStartup.get_startup_command()

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                REGISTRY_PATH,
                0,
                winreg.KEY_SET_VALUE
            ) as key:

                winreg.SetValueEx(
                    key,
                    REGISTRY_VALUE,
                    0,
                    winreg.REG_SZ,
                    command
                )

            return True

        except OSError as error:
            print("Could not enable startup:", error)
            return False

    @staticmethod
    def disable():

        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                REGISTRY_PATH,
                0,
                winreg.KEY_SET_VALUE
            ) as key:

                winreg.DeleteValue(
                    key,
                    REGISTRY_VALUE
                )

            return True

        except FileNotFoundError:
            return True

        except OSError as error:
            print("Could not disable startup:", error)
            return False
