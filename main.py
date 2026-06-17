def dec(func):
    print(func)
    def inner():
        print("inner")
    return inner

@dec
def target():
    print("target")




if __name__ == "__main__":
    target()