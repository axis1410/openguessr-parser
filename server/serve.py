import uvicorn

from config import HOST, PORT


def main() -> None:
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)


if __name__ == "__main__":
    main()
