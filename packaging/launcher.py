import json
import os
import subprocess
import sys
import webbrowser
from pathlib import Path

APP_NAME = "AIArcade"
PORTS = {"mystery": 8301, "kitchen": 8302, "quiz": 8303, "gateway": 8300, "web": 3100}


def data_folder():
    raise NotImplementedError


def load_settings():
    raise NotImplementedError


def first_run_popup():
    raise NotImplementedError


def test_key(settings):
    raise NotImplementedError


def start_services(settings):
    raise NotImplementedError


def stop_services(processes):
    raise NotImplementedError


def main():
    raise NotImplementedError


if __name__ == "__main__":
    main()
