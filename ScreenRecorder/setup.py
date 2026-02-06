from setuptools import setup, find_packages

setup(
    name="premium-screen-recorder",
    version="1.0.0",
    description="A premium screen recording application for Windows",
    author="Screen Recorder Dev Team",
    author_email="dev@screenrecorder.com",
    packages=find_packages(),
    install_requires=[
        "PyQt5==5.15.10",
        "opencv-python==4.8.1.78",
        "numpy==1.24.3",
        "pyautogui==0.9.54",
        "Pillow==10.0.1",
        "sounddevice==0.4.6",
        "scipy==1.11.3",
        "pywin32==306"
    ],
    entry_points={
        'console_scripts': [
            'screen-recorder=src.main:main',
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: Microsoft :: Windows",
    ],
    python_requires='>=3.7',
)