class Speaker:
    def play(self, title):
        raise NotImplementedError


class MusicPlayer(Speaker):
    def play(self, title):
        return f"playing: {title}"


class VideoPlayer(Speaker):
    def play(self, title):
        return f"playing: {title}"


class Playlist:
    def __init__(self, player):
        self._player = player

    def start(self, title):
        return self._player.play(title)


playlist = Playlist(MusicPlayer())
print(playlist.start("song"))
print(Playlist(VideoPlayer()).start("movie"))
print(len("composition"))
