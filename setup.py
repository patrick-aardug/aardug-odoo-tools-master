from setuptools import setup, find_packages

setup(
    name='aardug-odoo',
    version='0.9',
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'aardug-odoo = aardug_odoo.__main__:main',
        ],
    },
    install_requires=[],
)
