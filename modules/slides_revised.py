"""Simple, course-aligned presentation slides for CSSD 315 Brief 6 (Document Scanner App)."""

import streamlit as st


SLIDES = [
    "1. Title — DocuScan: Document Scanner App",
    "2. The Problem — Why Phone Photos Look Tilted",
    "3. Week 3 Recap — Homogeneous Coordinates",
    "4. Affine vs. Homography (Why Three Corners Fail)",
    "5. Step 1 — Finding the Page Corners",
    "6. Step 2 — Calculating the Homography",
    "7. Step 3 — Inverse Mapping (No Gaps or Holes)",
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

    elif index == 3:
        st.markdown("## 📐 Affine vs. Homography (Why Three Corners Fail)")
        col1, col2 = st.columns(2)
        with col1:
            st.error("### ❌ Affine Transform (Three Corners)")
            st.markdown(
                """
                - Always keeps **parallel lines parallel**.
                - Can move, rotate, resize, or slant a shape, turning a rectangle into a slanted parallelogram—**never** a trapezoid.
                - Because a tilted phone photo makes the far edge look narrower than the near edge, matching three corners always leaves the **fourth corner out of place**.
                """
            )
        with col2:
            st.success("### ✅ Homography / Projective (Four Corners)")
            st.markdown(
                """
                - Accounts for **camera perspective and depth**, allowing converging lines to be straightened back out.
                - Uses **all four corners** of the page to pull the narrower far edge back out to match the wider near edge.
                - Turns a tilted trapezoid back into a clean, straight-edged rectangle.
                """
            )
        st.markdown(
            "**How this relates to the app:** DocuScan always uses a full four-corner homography so handouts come out straight. "
            "You can see this difference live in **Mode 2 (Theory Lab)**, where the affine scan stays visibly slanted while the homography scan squares up cleanly."
        )

    elif index == 4:
        st.markdown("## 🔍 Step 1: Finding the Page Corners")
        st.markdown(
            """
            Before DocuScan can straighten a handout, it needs to locate where the paper sits in the photograph:

            1. **Greyscale & Blur:** Strips out colour distractions and gently smooths desk grain or camera noise.
            2. **Edge Detection (OpenCV):** Highlights sharp jumps in brightness—such as the contrast between a darker desk and bright white paper.
            3. **Outline & Corner Detection:** Traces closed shapes and picks the largest four-sided outline as the page boundary.
            4. **Consistent Corner Ordering:** Labels the corners in a fixed clockwise order—**Top-Left, Top-Right, Bottom-Right, Bottom-Left**—so the scan never flips or twists.
            5. **Manual Fallback:** If shadows, fingers, or a cluttered desk confuse automatic detection, the user can switch to manual mode and fine-tune each corner with sliders.

            **How this relates to the app:** OpenCV is only used here to help spot the page boundary; everything that follows—computing the perspective mapping and warping the image—is our own custom code.
            """
        )

    elif index == 5:
        st.markdown("## 🧮 Step 2: Calculating the Homography")
        st.markdown(
            """
            Once the four corners of the page are found in the photo, DocuScan needs a rule that translates every point on the tilted sheet to its matching spot on a flat page:

            - **Matching Landmarks:** The app pairs each detected corner from the angled photograph with the corresponding corner of a clean, flat output rectangle.
            - **Solving the Perspective Rule:** Using those four corner pairs, our custom `homography` module builds and solves a system of linear equations in Python (with NumPy) to find the exact projective transformation.
            - **Why All Four Corners Matter:** Every corner adds essential information about how the camera was tilted, allowing the app to undo perspective distortion evenly across the whole page.

            **How this relates to the app:** Whenever you press **Process & Generate Scan**, DocuScan calculates this homography from scratch using our own solver rather than calling OpenCV's built-in shortcut.
            """
        )

    elif index == 6:
        st.markdown("## 🔄 Step 3: Inverse Mapping (No Gaps or Holes)")
        col1, col2 = st.columns(2)
        with col1:
            st.error("### ❌ Forward Mapping (Leaves Holes)")
            st.markdown(
                """
                - Takes each pixel from the **tilted photo** and pushes it forward onto the flat page.
                - When the narrower far edge of the page is stretched wider, pixels spread apart.
                - **Result:** Unpainted black gaps and cracks appear across the finished scan.
                """
            )
        with col2:
            st.success("### ✅ Inverse Mapping (Every Pixel Filled)")
            st.markdown(
                """
                - Starts from the **blank flat output page** and visits every single output pixel in order.
                - Uses the reverse homography to look backwards into the original photo and ask: *"Where did this spot come from?"*
                - **Result:** Every pixel on the output page is guaranteed to be filled—zero holes.
                """
            )
        st.markdown(
            "**How this relates to the app:** Our custom `warp` module uses inverse mapping across the entire output page so even heavily tilted photos come out solid and complete."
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


def render_slides():
    st.markdown('<p class="main-header">🖥️ Presentation Slide Deck</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">CSSD 315 Computer Graphics • '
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
