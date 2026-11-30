class User:
    count = 0

    def __init__(self, name):
        self.name = name
        User.count += 1

    def __repr__(self):
        return f"User({self.name!r})"

    def describe(self, score):
        return f"{self.name}: {score}"

    @classmethod
    def anonymous(cls):
        return cls("anonymous")

    @staticmethod
    def valid_score(score):
        return 0 <= score <= 100


user = User("Ada")
print(user.describe(3))
print(user.name)
print(User.valid_score(3))
print(user.__dict__ == {"name": "Ada"})
