# This is a sample Python script.
import uvicorn

# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    uvicorn.run("src.apps.main:app", host="0.0.0.0", port=8000, reload=True)
