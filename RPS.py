def _counter(move: str) -> str:
    return {"R": "P", "P": "S", "S": "R"}[move]


def player(
    prev_play,
    opponent_history=[],
    my_history=[],
    play_order=[
        {
            "RR": 0, "RP": 0, "RS": 0,
            "PR": 0, "PP": 0, "PS": 0,
            "SR": 0, "SP": 0, "SS": 0,
        }
    ],
):
    if prev_play == "":
        opponent_history.clear()
        my_history.clear()
        play_order[0] = {
            "RR": 0, "RP": 0, "RS": 0,
            "PR": 0, "PP": 0, "PS": 0,
            "SR": 0, "SP": 0, "SS": 0,
        }
        guess = "R"
        my_history.append(guess)
        return guess

    opponent_history.append(prev_play)

    # Update Abbey-style 2-step transition table of my own moves
    if len(my_history) >= 2:
        last_two = "".join(my_history[-2:])
        if last_two in play_order[0]:
            play_order[0][last_two] += 1

    # 1. Periodic / n-gram predictor (Quincy & sequential bots)
    opp_pred = None
    for order in (5, 4, 3, 2):
        if len(opponent_history) > order:
            pattern = tuple(opponent_history[-order:])
            counts = {"R": 0, "P": 0, "S": 0}
            for i in range(len(opponent_history) - order):
                if tuple(opponent_history[i : i + order]) == pattern:
                    counts[opponent_history[i + order]] += 1
            if sum(counts.values()) > 0:
                opp_pred = max(counts, key=counts.get)
                break

    # 2. Kris check (opponent counters my previous move)
    kris_rate = 0.0
    if len(my_history) >= 2:
        kris_hits = sum(
            1 for i in range(1, len(opponent_history))
            if opponent_history[i] == _counter(my_history[i - 1])
        )
        kris_rate = kris_hits / (len(opponent_history) - 1)

    if len(opponent_history) >= 15 and kris_rate > 0.55:
        guess = _counter(_counter(my_history[-1]))
        my_history.append(guess)
        return guess

    # 3. Quincy check (exact 5-move cycle)
    if len(opponent_history) >= 10 and opponent_history[-5:] == opponent_history[-10:-5]:
        guess = _counter(opp_pred) if opp_pred else "P"
        my_history.append(guess)
        return guess

    # 4. Anti-Abbey predictor (predict Abbey's counter to my next move, then beat it)
    last_move = my_history[-1]
    candidates = [last_move + m for m in ("R", "P", "S")]
    best_seq = max(candidates, key=lambda seq: play_order[0][seq])
    predicted_my_next = best_seq[-1]
    abbey_move = _counter(predicted_my_next)
    anti_abbey_guess = _counter(abbey_move)

    # 5. Mrugesh / frequency fallback on short histories
    window = opponent_history[-10:]
    freq_move = max(("R", "P", "S"), key=lambda m: window.count(m))
    freq_guess = _counter(freq_move)

    if len(opponent_history) < 20:
        guess = _counter(opp_pred) if opp_pred else freq_guess
    else:
        guess = anti_abbey_guess

    my_history.append(guess)
    return guess