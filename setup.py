from setuptools import setup, find_packages

setup(
    name='health_fefo',
    version='7.0.0',
    description='Módulo health_fefo para GNU Health 5.0.6 / Tryton 7.0',
    packages=find_packages(),
    include_package_data=True,
    package_data={
        'health_fefo': [
            'tryton.cfg',
            '*.xml',
            '*.fodt',
            'view/*.xml',
        ],
    },
    entry_points={
        'trytond.modules': [
            'health_fefo = health_fefo',
        ],
    },
    zip_safe=False,
)
