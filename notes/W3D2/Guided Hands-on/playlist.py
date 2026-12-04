class Playlist:
    def __init__(self, songs):
        self.songs = songs

    def __len__(self):
        return len(self.songs)

    def __iter__(self):
        return iter(self.songs)

    def __contains__(self, song):
        return song in self.songs

playlist = Playlist([
    "Perfect",
    "Believer",
    "Shape of You"
])

print("Number of songs:", len(playlist))

print("\nSongs:")
for song in playlist:
    print(song)

print("\nIs Believer in playlist?", "Believer" in playlist)
print("Is Memories in playlist?", "Memories" in playlist)