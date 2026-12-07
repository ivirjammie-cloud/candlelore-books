# Online catalogue (catalog.json)

New books are added here, so no app update is needed.

Each book in "books":

    {
      "slug": "the-idiot",                 // folder with the chapter files: /the-idiot/0.json, 1.json, ...
      "title": "The Idiot",
      "author": "Fyodor Dostoevsky",
      "year": "1869",
      "cat": "World",                      // Horror, Romance, Mystery, Adventure, Sci-Fi, Classics, World, Children
      "about": "One or two sentences about the book.",
      "chapters": ["Part 1, Chapter 1", "..."],
      "cover": "full",                     // optional: covers/<slug>.jpg; "full" = title already printed on it, "art" = app prints the title
      "announced": "2026-12-07",           // optional: day the announcement is shown as
      "release": "2026-12-11"              // before this day: "Coming soon" only; from this day: readable
    }

For every release date the app makes two messages under the bell by itself
("N new books are coming on …" and, on the day, "N new books are here"),
and phones that see an announcement for the first time get a notification.

Extra messages can go in "news": { "id": 5000, "date": "2026-12-07", "icon": "megaphone-outline", "title": "...", "text": "...", "path": "/explore" }
