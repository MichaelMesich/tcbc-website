Viking Classic themed card update

This package includes a replacement section and a complete stylesheet.

1. Copy public/viking-theme.css into your local tcbc-website/public folder.
2. Open public/index.html in VS Code.
3. Replace the entire existing <section id="viking" ...> ... </section> with the contents of viking-section.html.
4. In the <head> of index.html, add <link rel="stylesheet" href="viking-theme.css"> after the existing CSS links.
5. Commit and push in GitHub Desktop, then run firebase deploy --only hosting.

The logo is linked from the official Viking Classic website. If it does not load or remote linking is restricted, download an authorized copy of the club's logo and change the image src to a local file in public/.
