class test() :
    attribute = 0

    def __init__(self) :
        print("test class")

    def test(self) :
        print("test method")

a=test()
a.test()
print(a.attribute)
a.attribute = 1
print(a.attribute)