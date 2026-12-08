import flet as ft


def main(page: ft.Page):
    page.title = "Card Deck & Hi-Lo Tracker"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 12
    page.window.width = 950
    page.window.height = 820

    # Card definitions & number mapping (1 = Ace ... 13 = King)
    ranks = [
        "Ace",
        "2",
        "3",
        "4",
        "5",
        "6",
        "7",
        "8",
        "9",
        "10",
        "Jack",
        "Queen",
        "King",
    ]
    num_to_rank = {str(i + 1): rank for i, rank in enumerate(ranks)}
    short_ranks = {
        "Ace": "A",
        "Jack": "J",
        "Queen": "Q",
        "King": "K",
    }

    # 4 Percentage Groups
    high_ranks = {"10", "Jack", "Queen", "King", "Ace"}
    high_mid_ranks = {"7", "8", "9"}
    mid_low_ranks = {"5", "6"}
    low_ranks = {"2", "3", "4"}

    # Hi-Lo Counting Values
    plus_one_ranks = {"2", "3", "4", "5", "6"}
    minus_one_ranks = {"10", "Jack", "Queen", "King", "Ace"}

    # Master lists (stores rank strings directly, disregarding suits)
    shoe = []
    cards_selected = []

    # UI References
    deck_input = ft.TextField(
        label="Decks",
        value="5",
        keyboard_type=ft.KeyboardType.NUMBER,
        width=85,
    )
    undo_btn = ft.OutlinedButton(
        content="Undo Last",
        icon=ft.Icons.UNDO,
        disabled=True,
    )

    # Card Input Field (1-13 + Enter)
    card_input = ft.TextField(
        label="Enter Card # (1=A, 2-10, 11=J, 12=Q, 13=K)",
        hint_text="Type 1-13 and press Enter...",
        keyboard_type=ft.KeyboardType.NUMBER,
        autofocus=True,
        expand=True,
    )
    input_feedback = ft.Text(size=12, color=ft.Colors.RED_400)

    # Overview of remaining totals for each rank
    cards_overview = ft.Row(wrap=True, spacing=8, run_spacing=8)

    # History Log Row (Scrollable horizontally for up to 20 cards)
    history_row = ft.Row(scroll=ft.ScrollMode.AUTO, spacing=6)

    # Bottom Dashboard Elements
    # Bottom Dashboard Elements (Larger for Desktop/Laptop)
    count_text = ft.Text(size=22, weight=ft.FontWeight.BOLD)
    rank_counts_row = ft.Row(wrap=True, spacing=8, run_spacing=8)
    pct_row_1 = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    pct_row_2 = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    selected_count_text = ft.Text(size=15, color=ft.Colors.GREY_300)

    def get_running_count():
        rc = 0
        for rank in cards_selected:
            if rank in plus_one_ranks:
                rc += 1
            elif rank in minus_one_ranks:
                rc -= 1
        return rc

    def update_history_ui():
        history_row.controls.clear()
        if not cards_selected:
            history_row.controls.append(
                ft.Text(
                    "No cards picked yet",
                    size=12,
                    color=ft.Colors.GREY_500,
                    italic=True,
                )
            )
            return

        # Grab the last 20 entered cards, newest first
        recent_20 = list(reversed(cards_selected[-20:]))
        for idx, rank in enumerate(recent_20):
            display_rank = short_ranks.get(rank, rank)
            badge_bg = (
                ft.Colors.BLUE_GREY_800 if idx == 0 else ft.Colors.SURFACE_CONTAINER
            )
            badge = ft.Container(
                content=ft.Text(
                    display_rank,
                    size=16,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.CYAN_200 if idx == 0 else ft.Colors.WHITE,
                ),
                bgcolor=badge_bg,
                padding=ft.Padding(12, 6, 12, 6),
                border_radius=6,
                border=ft.Border.all(
                    1, ft.Colors.BLUE_400 if idx == 0 else ft.Colors.GREY_800
                ),
            )

            history_row.controls.append(badge)

    def update_rank_counts_ui():
        rank_counts_row.controls.clear()
        tens_group = {"10", "Jack", "Queen", "King"}
        display_groups = [
            ("A's", {"Ace"}),
            ("10's", tens_group),
            ("9's", {"9"}),
            ("8's", {"8"}),
            ("7's", {"7"}),
            ("6's", {"6"}),
            ("5's", {"5"}),
            ("4's", {"4"}),
            ("3's", {"3"}),
            ("2's", {"2"}),
        ]

        for label, target_ranks in display_groups:
            cnt = sum(1 for r in shoe if r in target_ranks)
            chip = ft.Container(
                content=ft.Text(
                    f"{label} left: {cnt}",
                    size=15,
                    weight=ft.FontWeight.W_600,
                    color=ft.Colors.GREY_200 if cnt > 0 else ft.Colors.GREY_600,
                ),
                bgcolor=ft.Colors.SURFACE_CONTAINER,
                padding=ft.Padding(11, 6, 11, 6),
                border_radius=6,
            )

            rank_counts_row.controls.append(chip)

    def update_stats():
        total_left = len(shoe)
        undo_btn.disabled = len(cards_selected) == 0
        update_rank_counts_ui()

        if total_left == 0:
            count_text.value = (
                f"Running Count: {get_running_count():+d} | True Count: N/A"
            )
            count_text.color = ft.Colors.AMBER
            pct_row_1.value = "Shoe is empty! (0 cards left)"
            pct_row_1.color = ft.Colors.RED_400
            pct_row_2.value = ""
        else:
            running_count = get_running_count()
            decks_remaining = total_left / 52.0
            true_count = running_count / decks_remaining

            count_text.value = (
                f"Running Count: {running_count:+d} | "
                f"True Count: {true_count:+.2f} ({decks_remaining:.2f} decks left)"
            )
            count_text.color = (
                ft.Colors.CYAN_300 if true_count >= 0 else ft.Colors.ORANGE_300
            )

            high_cnt = sum(1 for r in shoe if r in high_ranks)
            high_mid_cnt = sum(1 for r in shoe if r in high_mid_ranks)
            mid_low_cnt = sum(1 for r in shoe if r in mid_low_ranks)
            low_cnt = sum(1 for r in shoe if r in low_ranks)

            high_pct = (high_cnt / total_left) * 100
            high_mid_pct = (high_mid_cnt / total_left) * 100
            mid_low_pct = (mid_low_cnt / total_left) * 100
            low_pct = (low_cnt / total_left) * 100

            pct_row_1.value = (
                f"High (10-A): {high_pct:.1f}% ({high_cnt}) | "
                f"High-Mid (7-9): {high_mid_pct:.1f}% ({high_mid_cnt})"
            )
            pct_row_1.color = ft.Colors.GREEN_400

            pct_row_2.value = (
                f"Mid-Low (5-6): {mid_low_pct:.1f}% ({mid_low_cnt}) | "
                f"Low (2-4): {low_pct:.1f}% ({low_cnt})"
            )
            pct_row_2.color = ft.Colors.LIGHT_BLUE_300

        selected_count_text.value = (
            f"Cards Remaining: {total_left} • Cards Picked: {len(cards_selected)}"
        )

    def refresh_ui():
        cards_overview.controls.clear()
        for idx, rank in enumerate(ranks, start=1):
            count = shoe.count(rank)
            display_rank = short_ranks.get(rank, rank)
            card_tile = ft.Container(
                content=ft.Column(
                    [
                        ft.Text(
                            f"#{idx} • {display_rank}",
                            size=12,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.GREY_300
                            if count > 0
                            else ft.Colors.GREY_600,
                        ),
                        ft.Text(
                            f"{count} left",
                            size=14,
                            weight=ft.FontWeight.W_700,
                            color=ft.Colors.WHITE if count > 0 else ft.Colors.RED_400,
                        ),
                    ],
                    spacing=2,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                bgcolor=ft.Colors.SURFACE_CONTAINER,
                padding=ft.Padding(12, 8, 12, 8),
                border_radius=8,
                border=ft.Border.all(
                    1, ft.Colors.GREY_700 if count > 0 else ft.Colors.GREY_900
                ),
            )
            cards_overview.controls.append(card_tile)

        update_history_ui()
        update_stats()
        page.update()

    async def on_card_submit(e):
        val = card_input.value.strip()
        card_input.value = ""
        input_feedback.value = ""

        if val not in num_to_rank:
            input_feedback.value = (
                f"Invalid input '{val}'. Enter a number from 1 to 13."
            )
            page.update()
            await card_input.focus()
            return

        target_rank = num_to_rank[val]
        if target_rank not in shoe:
            input_feedback.value = f"No {target_rank}s remaining in the shoe!"
            page.update()
            await card_input.focus()
            return

        shoe.remove(target_rank)
        cards_selected.append(target_rank)
        refresh_ui()
        await card_input.focus()

    card_input.on_submit = on_card_submit

    async def on_undo_click(e):
        if cards_selected:
            last_rank = cards_selected.pop()
            shoe.append(last_rank)
            input_feedback.value = ""
            refresh_ui()
            await card_input.focus()

    undo_btn.on_click = on_undo_click

    async def start_game(e):
        try:
            num_decks = int(deck_input.value)
            if num_decks < 1:
                return
        except ValueError:
            return

        shoe.clear()
        cards_selected.clear()
        input_feedback.value = ""
        card_input.disabled = False

        # 4 of each rank per deck (disregarding suits)
        for _ in range(num_decks):
            for r in ranks:
                shoe.extend([r] * 4)

        refresh_ui()
        await card_input.focus()

    def reset_or_quit(e):
        shoe.clear()
        cards_selected.clear()
        cards_overview.controls.clear()
        undo_btn.disabled = True
        card_input.disabled = True
        input_feedback.value = ""
        update_history_ui()
        rank_counts_row.controls.clear()
        count_text.value = "Session ended. Enter deck count to start again."
        count_text.color = ft.Colors.WHITE
        pct_row_1.value = ""
        pct_row_2.value = ""
        selected_count_text.value = ""
        page.update()

    # Top Control Bar
    top_bar = ft.Row(
        controls=[
            deck_input,
            ft.Button(
                content="Create",
                on_click=start_game,
                bgcolor=ft.Colors.BLUE_700,
                color=ft.Colors.WHITE,
            ),
            undo_btn,
            ft.OutlinedButton(content="Reset", on_click=reset_or_quit),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        wrap=True,
    )

    # Middle Section: Number Input + Suitless Totals Display
    middle_section = ft.Column(
        controls=[
            ft.Row([card_input]),
            input_feedback,
            ft.Text(
                "Remaining Cards by Rank:",
                size=12,
                weight=ft.FontWeight.BOLD,
                color=ft.Colors.GREY_400,
            ),
            cards_overview,
        ],
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=8,
    )

    # History Container
    history_section = ft.Column(
        controls=[
            ft.Text(
                "Last 20 Cards (Newest First):",
                size=11,
                color=ft.Colors.GREY_400,
            ),
            history_row,
        ],
        spacing=3,
    )

    # Bottom Stats Dashboard
    bottom_bar = ft.Container(
        content=ft.Column(
            [
                history_section,
                ft.Divider(height=4),
                count_text,
                rank_counts_row,
                ft.Divider(height=4),
                pct_row_1,
                pct_row_2,
                selected_count_text,
            ],
            spacing=4,
        ),
        padding=10,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        border_radius=10,
    )

    # Assemble Page
    page.add(
        top_bar,
        ft.Divider(height=6),
        middle_section,
        ft.Divider(height=6),
        bottom_bar,
    )

    # Initialize default 5-deck shoe on launch
    #start_game(None)
    # Initialize default 5-deck shoe on launch
    page.run_task(start_game, None)

ft.run(main)
#ft.run(main, view=ft.AppView.WEB_BROWSER)
