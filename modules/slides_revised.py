"""Simple, course-aligned presentation slides for CSSD 315 Brief 6 (Document Scanner App)."""

import streamlit as st


SLIDES = [
    "1. Title — DocuScan: Document Scanner App",
    "2. The Problem — Why Phone Photos Look Tilted",
    "3. Week 3 Recap — Homogeneous Coordinates",
    "4. Affine vs. Homography (Why 3 Points Fail)",
    "5. Step 1 — Finding the 4 Page Corners",
    "6. Step 2 — Solving the 3×3 Homography (Worked Example)",
    "7. Step 3 — Inverse Mapping (No Holes!)",
    "8. Step 4 — Bilinear Interpolation (Smooth Text)",
    "9. Step 5 — Clean-Up Filters & PDF Export",
    "10. Testing — OpenCV Check & 20-Photo Benchmark",
    "11. Live Demo & Class Activity",
]


def _render_slide_body(index: int):
    if index == 0:
        st.markdown("## 📄 DocuScan: Document Scanner App")
        st.markdown("### CSSD 315 Computer Graphics — Group Project (Slot B, Brief 6)")
        st.markdown(
            """
            **Topic Connection:** Week 3 — *Homogeneous Coordinates & Transformations*

            **What we built:** A Python app that takes an angled phone photo of a handout,
            straightens it using our own transformation maths, cleans up lighting/shadows,
            and saves a ready-to-share **PDF**.
            """
        )
        st.info(
            "**Presenter cue:** Introduce your group and state the goal in one sentence: "
            "*\"We built a document scanner from scratch using Week 3 transformation matrices so any angled phone photo becomes a flat PDF.\"*"
        )

    elif index == 1:
        st.markdown("## 📷 The Problem: Why Phone Photos Look Tilted")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(
                """
                When you photograph a flat page at an angle:
                - **Farther edges look shorter** than closer edges (perspective).
                - **Parallel sides appear to lean inward**, turning a rectangle into a **trapezoid**.
                - **Hands or room lights** create dark shadows across the paper.
                """
            )
        with col2:
            st.markdown(
                """
                **Simple example:**
                - Top edge of page in photo: **400 px** wide
                - Bottom edge of page in photo: **470 px** wide
                - Even though the real paper is rectangular, the bottom looks **70 px wider** because it is closer to the camera!
                """
            )
        st.info(
            "**Presenter cue:** Hold up a sheet of paper tilted slightly and point out that the top looks narrower than the bottom—that's the exact distortion our maths will undo."
        )

    elif index == 2:
        st.markdown("## ➕ Week 3 Recap: Homogeneous Coordinates")
        st.markdown(
            """
            In Week 3, we learned that a 2D point $(x, y)$ becomes **homogeneous** by adding an extra **1**:
            """
        )
        st.latex(r"(x, y) \;\longrightarrow\; \begin{bmatrix} x \\ y \\ 1 \end{bmatrix}")
        st.markdown(
            """
            **Why add the `1`?**
            1. **One matrix does everything:** A $2 \\times 2$ matrix can rotate or scale, but *cannot* translate (shift). With a $3 \\times 3$ matrix, translation, rotation, scaling, and shear are all just matrix multiplication.
            2. **Perspective becomes possible:** When the bottom value becomes $w' \\neq 1$, dividing by $w'$ lets us handle perspective!
            """
        )
        st.markdown("**Worked Example (from Week 3 lecture):** Move point $(2, 3)$ by $(+4, +1)$:")
        st.latex(
            r"\begin{bmatrix} 1 & 0 & 4 \\ 0 & 1 & 1 \\ 0 & 0 & 1 \end{bmatrix}"
            r"\begin{bmatrix} 2 \\ 3 \\ 1 \end{bmatrix}"
            r"= \begin{bmatrix} 2 + 4 \\ 3 + 1 \\ 1 \end{bmatrix}"
            r"= \begin{bmatrix} 6 \\ 4 \\ 1 \end{bmatrix} \;\longrightarrow\; (6, 4)"
        )
        st.info(
            "**Presenter cue:** Remind the class: *\"Adding the 1 is what lets us put every transform—including perspective—into a single 3×3 matrix.\"*"
        )

    elif index == 3:
        st.markdown("## 📐 Affine vs. Homography (Why 3 Points Fail)")
        col1, col2 = st.columns(2)
        with col1:
            st.error("### ❌ Affine Transform (3 points)")
            st.latex(
                r"\begin{bmatrix} x' \\ y' \\ 1 \end{bmatrix} = "
                r"\begin{bmatrix} a & b & t_x \\ c & d & t_y \\ 0 & 0 & 1 \end{bmatrix}"
                r"\begin{bmatrix} x \\ y \\ 1 \end{bmatrix}"
            )
            st.markdown(
                """
                - Bottom row is **locked** to `[0, 0, 1]`.
                - **6 unknowns** → needs only **3 corners**.
                - **Parallel lines always stay parallel.**
                - A rectangle can only become a parallelogram—**never** a trapezoid!
                - So if you match 3 corners of a tilted page, the **4th corner always misses**.
                """
            )
        with col2:
            st.success("### ✅ Homography / Projective (4 points)")
            st.latex(
                r"\begin{bmatrix} u' \\ v' \\ w' \end{bmatrix} = "
                r"\begin{bmatrix} h_{11} & h_{12} & h_{13} \\ h_{21} & h_{22} & h_{23} \\ h_{31} & h_{32} & 1 \end{bmatrix}"
                r"\begin{bmatrix} x \\ y \\ 1 \end{bmatrix}"
            )
            st.markdown(
                """
                - Bottom row is **unlocked**: `[h31, h32, 1]`.
                - **8 unknowns** → uses all **4 corners**.
                - After multiplying, we **divide by $w'$**: $(u, v) = (u'/w',\\; v'/w')$.
                - Dividing by $w'$ stretches the narrower far edge back out so all 4 corners become **90° right angles**.
                """
            )
        st.info(
            "**Presenter cue:** Mention that you will prove this live in **Mode 2 (Theory Lab)**—showing the 3-point affine scan slanted vs. the 4-point homography scan perfectly squared."
        )

    elif index == 4:
        st.markdown("## 🔍 Step 1: Finding the 4 Page Corners")
        st.markdown(
            """
            Before we can straighten the page, the app locates its 4 corners in the photo:

            1. **Greyscale & Blur:** Remove colour and smooth out small desk texture/noise.
            2. **Canny Edge Detection (OpenCV):** Finds sharp jumps in brightness (e.g., dark desk → white paper).
            3. **Contours & Polygon Fit:** Picks the largest **4-sided shape** as the page outline.
            4. **Order the 4 Corners:** Always sorted as **Top-Left → Top-Right → Bottom-Right → Bottom-Left**.
            5. **Manual Fallback:** If shadows or a busy desk confuse auto-detection, the user can adjust the 4 corners with sliders.
            """
        )
        st.info(
            "**Presenter cue:** Point out the handbook rule: *\"OpenCV is only used to help find the edges—all the homography and warping maths next is our own code.\"*"
        )

    elif index == 5:
        st.markdown("## 🧮 Step 2: Solving the 3×3 Homography (Worked Example)")
        st.markdown(
            """
            Our $3 \\times 3$ matrix $H$ has **9 numbers**. We fix $h_{33} = 1$, leaving **8 unknowns**:
            """
        )
        st.latex(
            r"u = \frac{h_{11}x + h_{12}y + h_{13}}{h_{31}x + h_{32}y + 1}, \qquad "
            r"v = \frac{h_{21}x + h_{22}y + h_{23}}{h_{31}x + h_{32}y + 1}"
        )
        st.markdown(
            """
            Multiply both sides by the bottom to turn each corner $(x, y) \\to (u, v)$ into **2 linear equations**:
            - **Equation for $u$:** $h_{11}x + h_{12}y + h_{13} - h_{31}(ux) - h_{32}(uy) = u$
            - **Equation for $v$:** $h_{21}x + h_{22}y + h_{23} - h_{31}(vx) - h_{32}(vy) = v$

            **4 corners × 2 equations = 8 equations** → an $8 \\times 8$ system $A\\mathbf{h} = \\mathbf{b}$, solved with `numpy.linalg.solve(A, b)`.
            """
        )
        st.success(
            "**Simple Worked Example (Top-Right corner):** Suppose photo corner `(520, 110)` maps to flat page corner `(400, 0)`:\n"
            "- $u$-row (`u = 400`): `[520, 110, 1, 0, 0, 0, -208000, -44000] = 400`\n"
            "- $v$-row (`v = 0`):   `[0, 0, 0, 520, 110, 1, 0, 0] = 0`\n"
            "Do this for all 4 corners → 8 rows → solve once in NumPy → we get $H$!"
        )
        st.info(
            "**Presenter cue:** Keep it simple: *\"8 unknowns need 8 equations. 4 corners give 2 equations each (one for x, one for y), and NumPy solves the 8×8 system for us.\"*"
        )

    elif index == 6:
        st.markdown("## 🔄 Step 3: Inverse Mapping (Why We Go Backwards)")
        col1, col2 = st.columns(2)
        with col1:
            st.error("### ❌ Forward Mapping (Leaves Holes)")
            st.markdown(
                """
                - Push each **input photo** pixel forward using $H$.
                - When stretching a small far edge into a wider flat edge, pixels spread apart.
                - **Result:** Empty black gaps / holes in the output scan!
                """
            )
        with col2:
            st.success("### ✅ Inverse Mapping (Every Pixel Filled)")
            st.markdown(
                """
                - Visit **every pixel $(u, v)$** in the clean output page.
                - Multiply by the inverse matrix $H^{-1}$ to ask: *"Where did this pixel come from in the photo?"*
                - **Result:** Zero holes—every single output pixel gets a colour!
                """
            )
        st.latex(
            r"\begin{bmatrix} x' \\ y' \\ w' \end{bmatrix} = H^{-1} \begin{bmatrix} u \\ v \\ 1 \end{bmatrix}"
            r"\;\longrightarrow\; (x, y) = \left(\frac{x'}{w'},\; \frac{y'}{w'}\right)"
        )
        st.info(
            "**Presenter cue:** One-liner to remember: *\"Forward mapping leaves holes; inverse mapping checks every output pixel and looks back into the photo, so nothing is missed.\"*"
        )

    elif index == 7:
        st.markdown("## 🎨 Step 4: Bilinear Interpolation (Smooth Text)")
        st.markdown(
            """
            Inverse mapping usually lands **between** pixels—for example at `(10.3, 20.8)` instead of a whole number.

            - **Nearest-neighbour** just picks 1 pixel → text looks jagged and blocky.
            - **Bilinear interpolation** blends the **4 surrounding pixels** using the decimal offsets $dx = 0.3$ and $dy = 0.8$:
            """
        )
        st.latex(
            r"I = (1-dx)(1-dy)I_{\text{TL}} + dx(1-dy)I_{\text{TR}} + (1-dx)dy\,I_{\text{BL}} + dx\,dy\,I_{\text{BR}}"
        )
        st.success(
            "**Quick Example:** Suppose the 4 surrounding pixel brightnesses are `200, 180, 60, 40` and `(dx, dy) = (0.3, 0.8)`:\n"
            "- Weights: `0.7×0.2 = 0.14`, `0.3×0.2 = 0.06`, `0.7×0.8 = 0.56`, `0.3×0.8 = 0.24` (always sum to **1.0**)\n"
            "- Output brightness = `0.14(200) + 0.06(180) + 0.56(60) + 0.24(40) = 82.0` → smooth, readable letters!"
        )
        st.info(
            "**Presenter cue:** Explain it as a weighted average: *\"The closer you are to one of the 4 neighbouring pixels, the more weight it gets.\"*"
        )

    elif index == 8:
        st.markdown("## ✨ Step 5: Clean-Up Filters & Multi-Page PDF")
        st.markdown(
            """
            Once the page is flat, the user picks a clean-up mode:
            - **Greyscale:** Removes colour distractions.
            - **B&W Photocopy (Adaptive Threshold):** Compares each pixel to its local neighbourhood so text turns crisp black and paper turns white—even inside a shadow.
            - **Shadow Removal:** Estimates the slow lighting gradient (heavy blur) and divides it out so bright and shaded areas match.
            - **Colour Enhance (CLAHE):** Boosts contrast while keeping original ink/highlight colours.
            - **PDF Export:** Saves a single scan or combines multiple scanned pages into one **PDF**.
            """
        )
        st.info(
            "**Presenter cue:** Highlight that shadow removal works by dividing the image by a heavily blurred version of itself, turning both bright paper and shadowed paper into clean white."
        )

    elif index == 9:
        st.markdown("## 🔬 Testing: OpenCV Check & 20-Photo Benchmark")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(
                """
                ### 1. Custom Warp vs. OpenCV
                - We compare our own inverse-mapping + bilinear warp against `cv2.warpPerspective`.
                - A **difference heatmap** and mean pixel error confirm our maths matches OpenCV to sub-pixel accuracy.
                """
            )
        with col2:
            st.markdown(
                """
                ### 2. 20-Photo Test Suite
                - Tested across **20 varied photos**: normal angles, steep tilts, heavy shadows, and busy backgrounds.
                - **Mode 3 (Course Benchmark)** runs all 20 automatically and reports the exact success rate and where manual fallback is needed.
                """
            )
        st.info(
            "**Presenter cue:** Be honest about hard cases (busy desks, low contrast, shadows)—that's why the manual corner fallback exists!"
        )

    elif index == 10:
        st.markdown("## 🚀 Live Demo & Class Activity")
        st.markdown(
            """
            **Let's see it working live right now!**

            1. **Mode 1 — Interactive Scanner:** Upload or take a live photo of a classmate's handout, flatten it, apply clean-up, check the OpenCV difference heatmap, and export PDF.
            2. **Mode 2 — Theory Lab:** Compare the 3-point **Affine** warp vs. our 4-point **Homography** warp side by side.
            3. **Mode 3 — Course Benchmark:** Run the 20-photo test suite and view the success rate + combined multi-page PDF.
            """
        )
        st.success("**Class Activity:** Volunteers photograph a page with their phone—we scan it live on screen!")
        st.info(
            "**Presenter cue:** Use the sidebar on the left to switch straight into Mode 1, Mode 2, and Mode 3."
        )


def render_slides():
    st.markdown('<p class="main-header">🖥️ Presentation Slide Deck</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">Simple, Course-Aligned Edition • CSSD 315 Computer Graphics • '
        'Week 3: Transformations • Brief 6: Document Scanner App</p>',
        unsafe_allow_html=True,
    )

    slide_index_key = "slide_idx"
    select_key = "slide_select"

    if slide_index_key not in st.session_state:
        st.session_state[slide_index_key] = 0
    if select_key not in st.session_state:
        st.session_state[select_key] = SLIDES[st.session_state[slide_index_key]]

    def go_to_slide(delta: int):
        new_idx = max(0, min(len(SLIDES) - 1, st.session_state[slide_index_key] + delta))
        st.session_state[slide_index_key] = new_idx
        st.session_state[select_key] = SLIDES[new_idx]

    def on_select_slide():
        st.session_state[slide_index_key] = SLIDES.index(st.session_state[select_key])

    nav_previous, nav_select, nav_next = st.columns([1, 4, 1])
    with nav_previous:
        st.button(
            "⬅️ Previous",
            on_click=go_to_slide,
            args=(-1,),
            use_container_width=True,
            disabled=st.session_state[slide_index_key] == 0,
            key="slide_previous_btn",
        )
    with nav_select:
        st.selectbox(
            "Jump to slide:",
            SLIDES,
            label_visibility="collapsed",
            key=select_key,
            on_change=on_select_slide,
        )
    with nav_next:
        st.button(
            "Next ➡️",
            on_click=go_to_slide,
            args=(1,),
            use_container_width=True,
            disabled=st.session_state[slide_index_key] == len(SLIDES) - 1,
            key="slide_next_btn",
        )

    index = st.session_state[slide_index_key]
    st.progress((index + 1) / len(SLIDES), text=f"Slide {index + 1} of {len(SLIDES)}")
    st.markdown("---")
    _render_slide_body(index)
