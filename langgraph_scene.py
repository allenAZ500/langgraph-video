import subprocess
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pydub")
from manim import *


def audio_len(path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        text=True,
    )
    return float(out.strip())


class LangGraphRetryScene(Scene):
    def wait_for(self, audio_path: str, used: float = 0.0) -> None:
        """Hold the frame for whatever time remains in the audio clip."""
        remaining = audio_len(audio_path) - used
        if remaining > 0:
            self.wait(remaining)

    def construct(self):
        beats = Path("audio_beats_lg")

        def make_node(label_text, sub_text, color, width=2.4, height=1.2):
            box = RoundedRectangle(
                corner_radius=0.15,
                width=width,
                height=height,
                color=color,
                fill_opacity=0.15,
            )
            label = Text(label_text, font_size=21, weight=BOLD).move_to(
                box.get_center() + UP * 0.18
            )
            sub = Text(sub_text, font_size=13, color=GRAY_B).move_to(
                box.get_center() + DOWN * 0.22
            )
            return VGroup(box, label, sub)

        def make_pill(text, color):
            box = RoundedRectangle(
                corner_radius=0.25,
                width=1.4,
                height=0.65,
                color=color,
                fill_opacity=0.18,
            )
            lbl = Text(text, font="Monospace", font_size=17, weight=BOLD, color=color)
            return VGroup(box, lbl)

        def make_state_panel(retries, status_text, error_text, border_color=BLUE_B):
            body = Text(
                f'State = {{"retries": {retries}, "status": "{status_text}", "error": {error_text}}}',
                font="Monospace",
                font_size=14,
                color=GRAY_A,
            )
            box = RoundedRectangle(
                corner_radius=0.1,
                width=max(7.8, body.width + 0.8),
                height=1.15,
                color=border_color,
                fill_color="#111111",
                fill_opacity=0.92,
            )
            body.move_to(box.get_center())
            return VGroup(box, body).to_edge(DOWN, buff=0.35)

        # --- Beat 0: Brief Origin & History ---
        b0 = str(beats / "00_origin.mp3")
        self.add_sound(b0)

        origin_title = Text(
            "How LangGraph Started", font_size=34, weight=BOLD, color=YELLOW_B
        ).to_edge(UP, buff=1.0)
        m1 = Text(
            "Oct 2022   ·  LangChain launches linear pipes",
            font="Monospace",
            font_size=19,
            color=BLUE_B,
        )
        m2 = Text(
            "2023       ·  AgentExecutor loops prove too rigid",
            font="Monospace",
            font_size=19,
            color=ORANGE,
        )
        m2_sub = Text(
            "              (black-box loop that called LLMs & tools until done)",
            font="Monospace",
            font_size=14,
            color=GRAY_B,
        )
        m3 = Text(
            "Jan 2024   ·  LangGraph ships stateful, cyclic graphs",
            font="Monospace",
            font_size=19,
            color=GREEN_B,
        )
        m3_sub = Text(
            "              (cyclic graph = arrows can loop back to earlier steps)",
            font="Monospace",
            font_size=14,
            color=GRAY_B,
        )
        timeline = (
            VGroup(
                m1,
                VGroup(m2, m2_sub).arrange(DOWN, aligned_edge=LEFT, buff=0.12),
                VGroup(m3, m3_sub).arrange(DOWN, aligned_edge=LEFT, buff=0.12),
            )
            .arrange(DOWN, aligned_edge=LEFT, buff=0.42)
            .move_to(DOWN * 0.25)
        )

        self.play(Write(origin_title), run_time=0.8)
        self.play(FadeIn(m1, shift=RIGHT * 0.2), run_time=0.7)
        self.play(
            FadeIn(m2, shift=RIGHT * 0.2),
            FadeIn(m2_sub, shift=RIGHT * 0.2),
            run_time=0.7,
        )
        self.play(
            FadeIn(m3, shift=RIGHT * 0.2),
            FadeIn(m3_sub, shift=RIGHT * 0.2),
            run_time=0.7,
        )
        self.wait_for(b0, used=2.9)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)

        # --- Beat 1: Hook ---
        b1 = str(beats / "01_hook.mp3")
        self.add_sound(b1)

        hook_title = Text(
            "When Linear Pipes Break", font_size=34, weight=BOLD, color=RED_B
        ).to_edge(UP, buff=1.1)
        pipe_line = Text(
            "prompt  |  llm  |  parser   -->   ValidationError!",
            font="Monospace",
            font_size=22,
            color=YELLOW_B,
        ).move_to(UP * 0.2)
        lg_banner = Text(
            "LangGraph: Stateful, Cyclic Workflows",
            font_size=26,
            weight=BOLD,
            color=BLUE_B,
        ).next_to(pipe_line, DOWN, buff=0.8)

        self.play(Write(hook_title), run_time=0.8)
        self.play(FadeIn(pipe_line, shift=RIGHT * 0.2), run_time=0.9)
        self.play(FadeIn(lg_banner, shift=UP * 0.2), run_time=0.9)
        self.wait_for(b1, used=2.6)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)

        # --- Beat 2: Shared State ---
        b2 = str(beats / "02_state.mp3")
        self.add_sound(b2)

        title = Text("LangGraph: Cyclic Retry Loop", font_size=34).to_edge(UP, buff=0.45)
        state_box = make_state_panel(0, "pending", "None", border_color=BLUE_B)

        self.play(Write(title), run_time=0.8)
        self.play(FadeIn(state_box, shift=UP * 0.2), run_time=0.9)
        self.wait_for(b2, used=1.7)

        # --- Beat 3: Nodes ---
        b3 = str(beats / "03_nodes.mp3")
        self.add_sound(b3)

        start_pill = make_pill("START", GRAY_B)
        gen_node = make_node("generate", "Call LLM", GREEN)
        val_node = make_node("validate", "Pydantic check", ORANGE)
        end_pill = make_pill("END", BLUE_B)

        graph = (
            VGroup(start_pill, gen_node, val_node, end_pill)
            .arrange(RIGHT, buff=0.65)
            .move_to(UP * 0.55)
        )
        if graph.width > config.frame_width - 1.0:
            graph.scale_to_fit_width(config.frame_width - 1.0)

        self.play(FadeIn(gen_node, shift=UP * 0.2), run_time=0.8)
        self.play(FadeIn(val_node, shift=UP * 0.2), run_time=0.8)
        self.wait_for(b3, used=1.6)

        # --- Beat 4: Normal Edges ---
        b4 = str(beats / "04_edges.mp3")
        self.add_sound(b4)

        e_start = Arrow(
            start_pill.get_right(), gen_node.get_left(), buff=0.08, color=GRAY_B
        )
        e_gen_val = Arrow(
            gen_node.get_right(), val_node.get_left(), buff=0.08, color=WHITE
        )

        self.play(FadeIn(start_pill), GrowArrow(e_start), run_time=0.8)
        self.play(GrowArrow(e_gen_val), run_time=0.7)
        self.wait_for(b4, used=1.5)

        # --- Beat 5: Conditional Edges ---
        b5 = str(beats / "05_conditional.mp3")
        self.add_sound(b5)

        e_end = Arrow(
            val_node.get_right(), end_pill.get_left(), buff=0.08, color=GREEN_B
        )
        valid_lbl = Text("valid", font="Monospace", font_size=14, color=GREEN_B).next_to(
            e_end, UP, buff=0.1
        )
        retry_arrow = CurvedArrow(
            start_point=val_node.get_bottom() + DOWN * 0.05,
            end_point=gen_node.get_bottom() + DOWN * 0.05,
            angle=-PI / 2.2,
            color=RED_B,
            stroke_width=4,
        )
        retry_lbl = Text(
            "invalid & retries < 3", font="Monospace", font_size=14, color=RED_B
        ).next_to(retry_arrow, DOWN, buff=0.12)

        self.play(FadeIn(end_pill), GrowArrow(e_end), FadeIn(valid_lbl), run_time=0.9)
        self.play(Create(retry_arrow), Write(retry_lbl), run_time=1.0)
        self.wait_for(b5, used=1.9)

        # --- Beat 6: Run 1 Fails ---
        b6 = str(beats / "06_run_fail.mp3")
        self.add_sound(b6)

        packet = Dot(radius=0.12, color=YELLOW).move_to(start_pill.get_top() + UP * 0.12)
        self.play(FadeIn(packet), run_time=0.4)
        self.play(packet.animate.move_to(gen_node.get_top() + UP * 0.12), run_time=0.7)
        self.play(packet.animate.move_to(val_node.get_top() + UP * 0.12), run_time=0.7)
        self.play(
            val_node[0].animate.set_stroke(RED, width=4),
            Transform(
                state_box,
                make_state_panel(
                    1, "invalid", '"Missing key: title"', border_color=RED_B
                ),
            ),
            run_time=0.8,
        )
        self.wait_for(b6, used=2.6)

        # --- Beat 7: Loop Back to Generate ---
        b7 = str(beats / "07_run_retry.mp3")
        self.add_sound(b7)

        self.play(
            MoveAlongPath(packet, retry_arrow),
            val_node[0].animate.set_stroke(ORANGE, width=2),
            run_time=1.2,
        )
        self.play(
            gen_node[0].animate.set_stroke(YELLOW, width=4),
            packet.animate.move_to(gen_node.get_top() + UP * 0.12),
            run_time=0.6,
        )
        self.play(gen_node[0].animate.set_stroke(GREEN, width=2), run_time=0.4)
        self.wait_for(b7, used=2.2)

        # --- Beat 8: Run 2 Passes ---
        b8 = str(beats / "08_run_pass.mp3")
        self.add_sound(b8)

        self.play(packet.animate.move_to(val_node.get_top() + UP * 0.12), run_time=0.7)
        self.play(
            val_node[0].animate.set_stroke(GREEN, width=4),
            Transform(
                state_box,
                make_state_panel(1, "valid", "None", border_color=GREEN_B),
            ),
            run_time=0.7,
        )
        self.play(packet.animate.move_to(end_pill.get_top() + UP * 0.12), run_time=0.8)
        self.wait_for(b8, used=2.2)

        # --- Beat 9: Minimal Python Code ---
        b9 = str(beats / "09_code.mp3")
        self.add_sound(b9)

        code_text = Text(
            "g = StateGraph(State)\n"
            'g.add_node("generate", generate)\n'
            'g.add_node("validate", validate)\n'
            'g.add_edge(START, "generate")\n'
            'g.add_edge("generate", "validate")\n'
            'g.add_conditional_edges("validate", route)\n'
            "app = g.compile()",
            font="Monospace",
            font_size=18,
            color=YELLOW_B,
            line_spacing=1.25,
        ).move_to(DOWN * 0.2)

        self.play(
            FadeOut(graph),
            FadeOut(e_start),
            FadeOut(e_gen_val),
            FadeOut(e_end),
            FadeOut(valid_lbl),
            FadeOut(retry_arrow),
            FadeOut(retry_lbl),
            FadeOut(packet),
            FadeOut(state_box),
            run_time=0.7,
        )
        self.play(Write(code_text), run_time=1.8)
        self.wait_for(b9, used=2.5)

        # --- Beat 10: Outro ---
        b10 = str(beats / "10_outro.mp3")
        self.add_sound(b10)

        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)

        end_title = Text(
            "LangChain vs. LangGraph", font_size=34, weight=BOLD, color=YELLOW_B
        ).to_edge(UP, buff=1.2)
        c1 = Text(
            "LangChain (LCEL)  ->  Clean, linear pipelines",
            font="Monospace",
            font_size=22,
            color=BLUE_B,
        )
        c2 = Text(
            "LangGraph         ->  State, branching & retry loops",
            font="Monospace",
            font_size=22,
            color=GREEN_B,
        )
        summary = (
            VGroup(c1, c2)
            .arrange(DOWN, aligned_edge=LEFT, buff=0.45)
            .move_to(UP * 0.1)
        )

        self.play(Write(end_title), run_time=0.7)
        self.play(FadeIn(c1, shift=RIGHT * 0.2), run_time=0.6)
        self.play(FadeIn(c2, shift=RIGHT * 0.2), run_time=0.6)
        self.wait_for(b10, used=2.5)

        self.wait(1.0)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)

