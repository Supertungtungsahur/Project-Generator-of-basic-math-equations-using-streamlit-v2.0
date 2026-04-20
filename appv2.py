import streamlit as st
import random
import math

# Функция для округления с выбором направления
def round_with_direction(value, decimals, direction):
    if direction == "up":
        return math.ceil(value * 10**decimals) / 10**decimals
    elif direction == "down":
        return math.floor(value * 10**decimals) / 10**decimals
    else:  # none
        return round(value, decimals)

# Initialization
if "variants" not in st.session_state:
    st.session_state.variants = {}
if "next_variant_id" not in st.session_state:
    st.session_state.next_variant_id = 1

st.title("Генератор вариантов уравнений")

# === Left panel: generation and selection of variants ===
with st.sidebar:
    st.header("Создать вариант")

    # Настройки округления для квадратных уравнений
    decimals = st.number_input("Знаков после запятой", min_value=0, max_value=5, value=2)
    rounding_options = ["никак (обычное)", "в большую сторону", "в меньшую сторону"]
    rounding_display = st.selectbox("Округление ответов:", rounding_options)
    rounding_dir = "none" if rounding_display == "никак (обыкое)" else rounding_display.replace("в ", "").replace(" сторону", "")

    st.info("Создайте вариант и выберите его из списка слева.")

    with st.form("settings_form", clear_on_submit=True):
        variant_name = st.text_input("Название варианта", f"Вариант {st.session_state.next_variant_id}")
        n_linear = st.number_input("Линейные (x + b = y)", min_value=0, max_value=25, value=5)
        n_quadratic = st.number_input("Квадратные (ax² + bx + c = 0)", min_value=0, max_value=25, value=5)
        submitted = st.form_submit_button("Сгенерировать вариант")

    if submitted:
        equations = []
        steps = []

        # 1. Simple linear: x + b = y
        for _ in range(n_linear):
            b = random.randint(-15, 15)
            y = random.randint(-20, 20)
            if b >= 0:
                eq = f"x + {b} = {y}"
            else:
                eq = f"x - {-b} = {y}"
            equations.append(f"Линейное: {eq}")
            x = y - b
            step = [
                f"x + {b} = {y}",
                f"Переносим {b} в правую часть:",
                f"x = {y} - ({b}) = {x}",
                f"Ответ: x = {x}",
            ]
            steps.append(step)

        # 2. Square: ax² + bx + c = 0
        for _ in range(n_quadratic):
            a = random.randint(1, 5)
            b = random.randint(-10, 10)
            c = random.randint(-15, 15)
            parts = [f"{a}x²"]
            if b != 0:
                if b > 0:
                    parts.append(f"+ {b}x")
                else:
                    parts.append(f"- {-b}x")
            if c != 0:
                if c > 0:
                    parts.append(f"+ {c}")
                else:
                    parts.append(f"- {-c}")
            eq = " ".join(parts) + " = 0"
            equations.append(f"Квадратное: {eq}")

            D = b * b - 4 * a * c
            if D < 0:
                step = [
                    f"{eq}",
                    f"Дискриминант: D = {b}² - 4·{a}·{c} = {D}",
                    f"D < 0 → нет решений",
                    f"Ответ: нет решений",
                ]
            elif D == 0:
                x = -b / (2 * a)
                x_rounded = round_with_direction(x, decimals, rounding_dir)
                step = [
                    f"{eq}",
                    f"Дискриминант: D = {b}² - 4·{a}·{c} = 0",
                    f"Один корень: x = {x:.{decimals}f}",
                    f"x ≈ {x_rounded} (округление: {rounding_display})",
                    f"Ответ: x = {x_rounded}",
                ]
            else:
                sqrt_d = math.sqrt(D)
                x1 = (-b + sqrt_d) / (2 * a)
                x2 = (-b - sqrt_d) / (2 * a)
                x1_rounded = round_with_direction(x1, decimals, rounding_dir)
                x2_rounded = round_with_direction(x2, decimals, rounding_dir)

                step = [
                    f"{eq}",
                    f"Дискриминант: D = {b}² - 4·{a}·{c} = {D}",
                    f"√D ≈ {sqrt_d:.{decimals}f}",
                    f"x₁ = ({-b}+√D)/(2·{a}) ≈ {x1:.{decimals}f}",
                    f"x₂ = ({-b}-√D)/(2·{a}) ≈ {x2:.{decimals}f}",
                    f"Округленные (напр. {rounding_display}): x₁ ≈ {x1_rounded}, x₂ ≈ {x2_rounded}",
                    f"Ответ: x₁ = {x1_rounded}, x₂ = {x2_rounded}",
                ]
            steps.append(step)

        variant_id = st.session_state.next_variant_id
        # Сохраняем также настройки округления для отображения
        st.session_state.variants[variant_id] = {
            "name": variant_name,
            "equations": equations,
            "steps": steps,
            "decimals": decimals,
            "rounding_dir": rounding_dir,
        }
        st.session_state.next_variant_id += 1
        st.success("Вариант создан!", icon="✅")

    # List of created variants and sidepanel
    if st.session_state.variants:
        st.divider()
        st.subheader("Выбор варианта")

        variant_ids = list(st.session_state.variants.keys())
        variant_names = [f"{vid}. {st.session_state.variants[vid]['name']}" for vid in variant_ids]

        selected_idx = st.selectbox(
            "Выберите вариант",
            options=range(len(variant_names)),
            format_func=lambda i: variant_names[i],
            index=None,
            key="sidebar_variant_select",
        )

        if selected_idx is not None:
            st.session_state.current_variant_id = variant_ids[selected_idx]

# === Main ===
if st.session_state.get("current_variant_id") is not None:
    vid = st.session_state.current_variant_id
    data = st.session_state.variants[vid]

    st.markdown(f"### Вариант: {data['name']}")
    if 'decimals' in data:
        st.caption(f"Настройки округления: {data['decimals']} знаков, {data['rounding_dir']}")
    st.markdown("---")

    for i, eq in enumerate(data["equations"], 1):
        st.markdown(f"**{i}.**  {eq}")

    # Conditions of showing solution
    key_show = f"show_solution_{vid}"
    if key_show not in st.session_state:
        st.session_state[key_show] = False

    # Buttons
    cols = st.columns([1, 1])
    with cols[0]:
        delete = st.button("Удалить вариант", key=f"delete_{vid}", type="secondary")
    with cols[1]:
        show = st.button(
            "Показать решение" if not st.session_state[key_show] else "Скрыть решение",
            key=f"show_solution_btn_{vid}",
            type="secondary",
        )

    if delete:
        del st.session_state.variants[vid]
        if key_show in st.session_state:
            del st.session_state[key_show]
        if "current_variant_id" in st.session_state:
            del st.session_state.current_variant_id
        st.rerun()

    if show:
        st.session_state[key_show] = not st.session_state[key_show]
        st.rerun()

    if st.session_state[key_show]:
        st.divider()
        st.markdown("##### Решения и ответы")
        for i, step_list in enumerate(data["steps"], 1):
            st.markdown(f"**{i}.**")
            for line in step_list:
                st.markdown(f"  {line}")
            st.markdown("---")