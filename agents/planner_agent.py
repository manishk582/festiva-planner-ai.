class PlannerAgent:
    """Creates practical event plans from structured requirements and RAG context."""

    def generate_plan(
        self,
        event_type: str,
        city: str,
        budget: float,
        context: str,
        preferences: str | None = None,
        budget_breakdown: dict[str, float] | None = None,
    ) -> dict:
        event_key = event_type.strip().lower()
        vendor_categories = self._vendor_categories(event_key)
        timeline = self._timeline(event_key)
        checklist = self._checklist(event_key, preferences)
        tier = self._budget_tier(event_key, budget)
        budget_note = self._budget_note(budget_breakdown)
        research_note = self._research_note(context)

        summary = (
            f"{event_type.title()} plan for {city.title()} with a {tier} budget of Rs. {budget:,.0f}. "
            f"{budget_note} {research_note}"
        ).strip()

        return {
            "summary": summary,
            "timeline": timeline,
            "checklist": checklist,
            "vendor_categories": vendor_categories,
            "next_steps": [
                "Freeze guest count and event date",
                "Shortlist venue and catering vendors",
                "Confirm priority experiences from the preferences",
                "Keep a 10 percent contingency buffer before signing contracts",
            ],
        }

    def _timeline(self, event_type: str) -> list[str]:
        timelines = {
            "wedding": [
                "12 months out: finalize budget, guest count, theme, date, and venue shortlist",
                "9 months out: book venue, caterer, photographer, decorator, and entertainment",
                "6 months out: send save-the-dates, plan outfits, book transport and guest stays",
                "3 months out: finalize menu, decor mockups, ceremony flow, and invitations",
                "1 month out: confirm vendor contracts, run sheet, seating, payments, and permits",
                "1 week out: lock headcount, emergency kit, vendor arrival times, and family roles",
                "Event day: execute run sheet, guest coordination, photo moments, and closing payments",
            ],
            "corporate": [
                "6 months out: define event objective, audience, budget, city, and success metrics",
                "4 months out: book venue, A/V, catering, speakers, branding, and registration flow",
                "2 months out: finalize agenda, travel support, sponsor assets, and communication plan",
                "1 month out: confirm attendees, dietary needs, production checklist, and vendor SLAs",
                "1 week out: run tech rehearsal, print badges, brief hosts, and freeze run-of-show",
                "Event day: manage registration, stage cues, feedback capture, and vendor closeout",
            ],
            "birthday": [
                "8 weeks out: choose theme, venue, guest count, budget, and entertainment format",
                "6 weeks out: book venue, caterer, decorator, photographer, and cake vendor",
                "3 weeks out: send invites, finalize menu, games, playlist, and return gifts",
                "1 week out: confirm RSVPs, setup timing, vendor arrivals, and payment balance",
                "Event day: supervise setup, guest flow, cake moment, photos, and wrap-up",
            ],
            "anniversary": [
                "8 weeks out: pick date, guest count, venue style, budget, and celebration theme",
                "6 weeks out: book venue, catering, decor, photography, and entertainment",
                "3 weeks out: finalize invites, menu, speeches, playlist, and special moments",
                "1 week out: confirm vendors, seating, cake, family coordination, and payments",
                "Event day: manage setup, guest welcome, ceremony moments, dinner, and closeout",
            ],
        }
        return timelines.get(event_type, timelines["wedding"])

    def _checklist(self, event_type: str, preferences: str | None) -> list[str]:
        common = [
            "Finalize guest count and event date",
            "Approve venue contract and cancellation terms",
            "Confirm catering menu and dietary alternatives",
            "Create vendor contact sheet and payment tracker",
            "Prepare event-day run sheet",
        ]

        event_specific = {
            "wedding": [
                "Create ceremony and reception flow",
                "Plan family photos and bridal entry sequence",
                "Confirm makeup, attire, gifts, and guest accommodation",
            ],
            "corporate": [
                "Define business objective and attendee journey",
                "Confirm A/V, branding, registration desk, and speaker support",
                "Prepare feedback form and post-event reporting metrics",
            ],
            "birthday": [
                "Finalize cake design, games, playlist, and return gifts",
                "Plan child safety or crowd-flow support if needed",
            ],
            "anniversary": [
                "Plan speeches, memory wall, couple entry, and cake moment",
                "Coordinate family surprises and photo montage",
            ],
        }

        checklist = common + event_specific.get(event_type, [])
        if preferences:
            checklist.append(f"Validate preference details: {preferences}")
        return checklist

    def _vendor_categories(self, event_type: str) -> list[str]:
        categories = {
            "wedding": ["Venue", "Catering", "Decor", "Photography", "Entertainment", "Transportation", "Attire"],
            "corporate": ["Venue", "Catering", "Entertainment", "Transportation", "Miscellaneous"],
            "birthday": ["Venue", "Catering", "Decor", "Photography", "Entertainment"],
            "anniversary": ["Venue", "Catering", "Decor", "Photography", "Entertainment"],
        }
        return categories.get(event_type, ["Venue", "Catering", "Decor", "Photography", "Miscellaneous"])

    def _budget_tier(self, event_type: str, budget: float) -> str:
        thresholds = {
            "wedding": (700000, 1500000),
            "corporate": (300000, 900000),
            "birthday": (80000, 250000),
            "anniversary": (100000, 350000),
        }
        lean, premium = thresholds.get(event_type, (100000, 500000))
        if budget < lean:
            return "lean"
        if budget > premium:
            return "premium"
        return "balanced"

    def _budget_note(self, budget_breakdown: dict[str, float] | None) -> str:
        if not budget_breakdown:
            return ""

        top_category, top_amount = max(budget_breakdown.items(), key=lambda item: item[1])
        clean_name = top_category.replace("_cost", "").replace("_", " ")
        return f"The largest allocation is {clean_name} at Rs. {top_amount:,.0f}."

    def _research_note(self, context: str) -> str:
        if not context or context == "Knowledge base not initialized.":
            return "Use the checklist as the operating plan and refine it after vendor discovery."

        first_line = next((line.strip("- ").strip() for line in context.splitlines() if line.strip()), "")
        if not first_line:
            return ""
        return f"Knowledge base signal: {first_line[:140]}"
