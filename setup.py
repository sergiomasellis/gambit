from setuptools import setup, find_packages

setup(
    name="gambit-coding-agent",
    version="0.1.0",
    description="A coding agent for gambit",
    author="Your Name",
    packages=find_packages(),
    install_requires=[],
    entry_points={
        "console_scripts": [
            # creates a `gambit` command that calls gambit_coding_agent.cli:main
            "gambit=gambit_coding_agent.cli:main",
        ]
    },
)