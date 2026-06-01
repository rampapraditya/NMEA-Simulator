## Setup Virtual Environment

``` bash
Dibuat dengan bahasa python untuk generate NMEA untuk keperluan simulasi kapal
```

### 1. Buat virtual environment

``` bash
python -m venv venv
```

### 2. Aktifkan virtual environment

**Windows**

``` bash
venv\Scripts\activate
```

**Linux / macOS**

``` bash
source venv/bin/activate
```

### 3. Nonaktifkan virtual environment

``` bash
deactivate
```

------------------------------------------------------------------------

## Requirements

### Export daftar package ke `requirements.txt`

``` bash
pip freeze > requirements.txt
```

### Install package dari `requirements.txt`

``` bash
pip install -r requirements.txt
```
### Cara Membuat Installer

``` bash
pyinstaller --onefile main.py
```