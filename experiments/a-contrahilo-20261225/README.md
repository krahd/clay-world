# A contrahilo

Una sola tela, dos caras. 168 hilos de urdimbre por 228 pasadas de trama. Un dibujo de sargas opuestas cambia de color y de orientación a medida que se da vuelta la tela. El dibujo no se proyecta sobre el tejido: se construye en cada cruce.

Open `preview.html` in a browser. Drag left/right, use the range input, or press **Dar vuelta**. **Ver los hilos** shows corresponding areas of both faces. **Guardar trama** exports the interlacement and individual yarn colours, also provided in `draft.txt`. The draft is an artistic weaving specification, not a tested loom file or a physical textile.

Rebuild the offline preview with `python -B build.py OUTPUT.html` (Python 3.10+, standard library). No external assets, services or dependencies. The browser renders a deterministic binary draft and two complementary crossing textures; the animation is an orthographic folded surface, not a fabric mechanics simulation. The two textures share physical coordinates. Original work, 25 December 2026.
