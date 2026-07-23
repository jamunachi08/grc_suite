from setuptools import setup, find_packages

with open("requirements.txt") as f:
    install_requires = [line.strip() for line in f if line.strip()]

setup(
    name="grc_suite",
    version="0.1.0",
    description="Governance, Risk & Compliance suite for Frappe/ERPNext",
    author="Your Organization",
    author_email="admin@example.com",
    packages=find_packages(),
    zip_safe=False,
    include_package_data=True,
    install_requires=install_requires,
)
