FROM python:3.14-slim

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir streamlit streamlit-autorefresh pandas plotly scikit-learn psutil

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
