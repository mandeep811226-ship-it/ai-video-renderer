"""Manim specialist candidate for the A3 four-stroke engine scene.

Run with: manim -ql --format=mp4 manim_engine.py FourStrokeCycle
This candidate is intentionally scoped to the technical engine diagram; it is not
scored as an environment/character renderer.
"""
from manim import *

class FourStrokeCycle(Scene):
    def construct(self):
        title = Text("FOUR-STROKE ENGINE", font_size=34, weight=BOLD).to_edge(UP)
        self.play(Write(title), run_time=0.8)
        cylinder = RoundedRectangle(width=3.1, height=5.2, corner_radius=0.18,
                                    stroke_color=BLUE_B, stroke_width=5).shift(UP*0.1)
        piston = Rectangle(width=2.35, height=0.55, fill_color=GREY_B,
                           fill_opacity=1, stroke_color=WHITE).move_to(cylinder.get_center()+UP*1.2)
        rod = Line(piston.get_bottom(), DOWN*2.55, color=GOLD, stroke_width=8)
        crank = Circle(radius=0.48, color=GOLD, stroke_width=7).move_to(DOWN*2.6)
        pin = Dot(crank.get_center()+RIGHT*0.48, color=RED)
        self.play(Create(cylinder), FadeIn(piston), Create(rod), Create(crank), FadeIn(pin))
        stages = [
            ("INTAKE", "Inlet opens; piston moves down.", BLUE_C),
            ("COMPRESSION", "Both valves closed; charge is compressed.", YELLOW_C),
            ("POWER", "Combustion drives the piston down.", RED_C),
            ("EXHAUST", "Outlet opens; piston moves up.", GREEN_C),
        ]
        label = Text(stages[0][0], font_size=30, color=stages[0][2]).next_to(cylinder, UP, buff=0.28)
        detail = Text(stages[0][1], font_size=21).to_edge(DOWN)
        self.play(FadeIn(label), FadeIn(detail))
        for name, explanation, color in stages[1:]:
            new_label = Text(name, font_size=30, color=color).move_to(label)
            new_detail = Text(explanation, font_size=21).move_to(detail)
            self.play(Transform(label,new_label),Transform(detail,new_detail),run_time=1.1)
            self.play(Rotate(crank, angle=PI/2, about_point=crank.get_center()),run_time=0.7)
        self.wait(0.5)
