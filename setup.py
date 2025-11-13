from setuptools import setup, find_packages

setup(
    name="my-authenticator",
    version="0.1.0",
    description="A cross-platform TOTP authenticator",
    packages=find_packages(),
    install_requires=[
        "pyotp>=2.8.0",
        "qrcode>=7.4.0",
        "pillow>=10.0.0",
    ],
    entry_points={
        'console_scripts': [
            'auth-cli=cli.interface:main',
        ],
    },
    python_requires='>=3.7',
)