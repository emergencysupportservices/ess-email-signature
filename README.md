# Emergency Support Services email signatures

Images for the Emergency Support Services email signatures used in Front.

The whole signature card is drawn as images, because dark mode in email apps
(Front, Gmail, Outlook, Apple Mail) recolors HTML backgrounds and text but
leaves images alone. The card is cut into slices so the phone, cell, email and
website lines each keep their own link.

- `common/` - slices shared by everyone: the ESS badge, the main phone number, the website line, the mailing address and the mountain scene along the bottom.
- `people/<name>/` - each person's name, cell and email slices and `signature.html` (paste into Front in HTML mode).
- `art/` - the badge, icons and mountain scene the cards are drawn from.
- `tools/make_card.py` - builds the slices and HTML.

Add a teammate:

```
python3 tools/make_card.py --name "First Last" --email first@firesupport.com --cell "480-666-0000"
```

Add `--title "Job Title"` to show a title under the name.

Shared inbox cards (`people/ess-main`, `people/ess-dispatch`, `people/ess-finance`) hold only the image slices; their HTML is kept in the private ESS knowledge base.

The signatures load these images through jsDelivr (`https://cdn.jsdelivr.net/gh/emergencysupportservices/ess-email-signature@main/...`). A changed image can take up to 12 hours to show there.

Don't rename, move or delete files here: live email signatures load them.
