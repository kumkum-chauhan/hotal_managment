@echo off
echo Installing requirements...
python -m pip install -r requirements.txt || py -m pip install -r requirements.txt || pip install -r requirements.txt

echo Starting Streamlit app...
python -m streamlit run app.py || py -m streamlit run app.py || streamlit run app.py
pause
