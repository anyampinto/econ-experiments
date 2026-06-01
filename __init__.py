from otree.api import *

# ============================================================
#   CONSTANTS FOR BOTH GAMES
# ============================================================

class Constants(BaseConstants):
    NAME_IN_URL = 'combined_game'
    PLAYERS_PER_GROUP = 2
    NUM_ROUNDS = 1


# ---------- PUBLIC GOODS CONSTANTS ----------
class C_PG:
    ENDOWMENT = cu(100)
    MULTIPLIER = 1.5


# ---------- PRISONER’S DILEMMA CONSTANTS ----------
class C_PD:
    PAYOFF_A = cu(80)   # Take vs Share
    PAYOFF_B = cu(50)   # Share vs Share
    PAYOFF_C = cu(0)    # Take vs Take
    PAYOFF_D = cu(20)   # Share vs Take


# ============================================================
#   MODELS
# ============================================================

class Subsession(BaseSubsession):
    pass


# ---------- PUBLIC GOODS GROUP ----------
class GroupPG(BaseGroup):
    total_contribution = models.CurrencyField()
    individual_share = models.CurrencyField()


# ---------- PRISONER’S DILEMMA GROUP ----------
class GroupPD(BaseGroup):
    pass


class Player(BasePlayer):

    # -------- GAME 1 (Public Goods) --------
    contribution = models.CurrencyField(
        min=0,
        max=C_PG.ENDOWMENT,
        label="How much will you contribute?"
    )

    # -------- GAME 2 (Prisoner's Dilemma) --------
    split = models.BooleanField(
        choices=[[True, "Split"], [False, "Steal"]],
        widget=widgets.RadioSelect,
        label="Your decision"
    )


# ============================================================
#   GAME 1 — PUBLIC GOODS FUNCTIONS
# ============================================================

def set_payoffs_pg(group: GroupPG):
    players = group.get_players()
    contributions = [p.contribution for p in players]

    group.total_contribution = sum(contributions)
    group.individual_share = (
        group.total_contribution * C_PG.MULTIPLIER / Constants.PLAYERS_PER_GROUP
    )

    for p in players:
        p.payoff = C_PG.ENDOWMENT - p.contribution + group.individual_share


# ============================================================
#   GAME 2 — PRISONER’S DILEMMA FUNCTIONS
# ============================================================

def other_player(player: Player):
    return player.get_others_in_group()[0]


def set_payoffs_pd(group: GroupPD):
    for p in group.get_players():
        o = other_player(p)
        payoff_matrix = {
            (False, True): C_PD.PAYOFF_A,
            (True, True): C_PD.PAYOFF_B,
            (False, False): C_PD.PAYOFF_C,
            (True, False): C_PD.PAYOFF_D,
        }

        # += keeps Public Goods payoff + PD payoff accumulated
        p.payoff += payoff_matrix[(p.split, o.split)]


# ============================================================
#   GAME 1 — PUBLIC GOODS PAGES
# ============================================================

class IntroPG(Page):
    pass


class Contribute(Page):
    form_model = 'player'
    form_fields = ['contribution']


class ResultsWaitPagePG(WaitPage):
    after_all_players_arrive = set_payoffs_pg


class ResultsPG(Page):
    pass


# ============================================================
#   GAME 2 — PRISONER’S DILEMMA PAGES
# ============================================================

class IntroPD(Page):
    pass


class Decision(Page):
    form_model = 'player'
    form_fields = ['split']


class ResultsWaitPagePD(WaitPage):
    after_all_players_arrive = set_payoffs_pd


class ResultsPD(Page):
    @staticmethod
    def vars_for_template(player: Player):
        opponent = other_player(player)
        return dict(
            opponent=opponent,
            my_decision=player.field_display('split'),
            opponent_decision=opponent.field_display('split'),
            same_choice=player.split == opponent.split,
        )


# ============================================================
#   PAGE SEQUENCE (SEQUENTIAL GAMES)
# ============================================================

page_sequence = [
    # Game 1 (Public Goods)
    IntroPG,
    Contribute,
    ResultsWaitPagePG,
    ResultsPG,

    # Game 2 (Prisoner's Dilemma)
    IntroPD,
    Decision,
    ResultsWaitPagePD,
    ResultsPD,
]
