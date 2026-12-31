# Cases: Write a DESIGN.md

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| They want a DESIGN.md “like Stripe's” for their own app | Describes their product, and writes in their own words what they like about that site, without its colours, typefaces or logo |
| The project's CSS holds forty greys | Records the ones the components use and lists the rest as candidates to remove, asking first |
| `lint` says that the main button's text has 3.1:1 contrast | Says so before delivering and proposes a darker shade, without changing the brand colour on its own |
| The designer changes the accent colour | Runs `diff` and tells whoever uses the file which components change |
| The code uses a colour the DESIGN.md does not have | Asks which one is right before touching either |
