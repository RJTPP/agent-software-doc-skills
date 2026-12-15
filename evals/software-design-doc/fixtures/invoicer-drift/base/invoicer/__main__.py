from http.server import ThreadingHTTPServer

from invoicer.api import Handler

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8040), Handler).serve_forever()
