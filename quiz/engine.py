import threading
import time
import uuid

import brains
import rules


class Game:
    def __init__(self, topic, players):
        self.id = uuid.uuid4().hex
        self.topic = rules.clean_topic(topic)
        self.players = list(players)
        self.human = self.players[0]
        self.scores = {name: 0 for name in self.players + brains.CONTESTANT_NAMES}
        self.round = 0
        self.state = "between"
        self.question = None
        self._key = None
        self._writer_state = None
        self.asked_at = None
        self.answers = {}
        self.history = []
        self.lock = threading.RLock()
        self._panel = None
        self.request_id = None

    def _start_panel(self, question, writer_state):
        holder = {}

        def work():
            holder["result"] = brains.ask_panel(question, writer_state, self.request_id)

        thread = threading.Thread(target=work, daemon=True)
        thread.start()
        self._panel = (thread, holder)

    def _panel_result(self):
        thread, holder = self._panel
        thread.join(timeout=rules.ANSWER_SECONDS + 30)
        return holder.get("result") or ({name: None for name in ["fact_checker", *brains.CONTESTANT_NAMES]}, None)

    def next_round(self):
        with self.lock:
            if self.state == "asking":
                raise rules.BadMove("Finish this round first.")
            if self.state == "finished" or self.round >= rules.ROUNDS:
                raise rules.BadMove("The game is over.")
            self.round += 1
            draft, writer_state = brains.write_question(self.topic, self.round, self.request_id)
            if draft is None:
                self.history.append({"round": self.round, "skipped": True,
                                     "note": "The question writer failed, so this round was skipped. Scores are unchanged."})
                self.state = "finished" if self.round >= rules.ROUNDS else "between"
                return self.view()
            fair = rules.shuffled(draft)
            self._key = fair.correct
            self._writer_state = writer_state
            self.question = {"question": fair.question, "options": fair.options}
            self.answers = {}
            self.asked_at = time.time()
            self.state = "asking"
            self._start_panel(self.question, writer_state)
            return self.view()

    def answer(self, player, choice, now=None):
        with self.lock:
            if self.state != "asking":
                raise rules.BadMove("There is no open question.")
            if player in self.answers:
                raise rules.BadMove("You already answered this round.")
            if not isinstance(choice, int) or isinstance(choice, bool) or not 0 <= choice <= 3:
                raise rules.BadMove("Pick one of the four options.")
            on_time = rules.in_time(self.asked_at, time.time() if now is None else now)
            self.answers[player] = choice if on_time else None
            result = self.finish_round()
            if not on_time:
                result["late"] = True
            return result

    def time_is_up(self, now=None):
        return self.state == "asking" and not rules.in_time(self.asked_at, time.time() if now is None else now)

    def finish_round(self):
        with self.lock:
            if self.state != "asking":
                raise rules.BadMove("There is no open question.")
            panel, host = self._panel_result()
            choices = {player: self.answers.get(player) for player in self.players}
            reasons = {}
            for name in brains.CONTESTANT_NAMES:
                answer = panel.get(name)
                choices[name] = answer.choice if answer else None
                reasons[name] = answer.reason if answer else "No answer."
            checker = panel.get("fact_checker")
            disputed = checker is not None and checker.choice != self._key
            if not disputed:
                self.scores = rules.score(self.scores, self._key, choices)
            self.history.append({
                "round": self.round, "question": self.question["question"], "options": self.question["options"],
                "correct": self._key, "choices": choices, "reasons": reasons,
                "host": host.line if host else None, "disputed": disputed,
                "note": "The fact checker disputed the answer key, so no points this round." if disputed else None,
            })
            self.question, self._key, self._writer_state, self.asked_at = None, None, None, None
            self.state = "finished" if self.round >= rules.ROUNDS else "between"
            return self.view()

    def view(self):
        with self.lock:
            seconds_left = None
            if self.state == "asking":
                seconds_left = max(0, int(rules.ANSWER_SECONDS - (time.time() - self.asked_at)))
            result = {
                "id": self.id, "topic": self.topic, "round": self.round, "rounds": rules.ROUNDS,
                "state": self.state, "question": dict(self.question) if self.question else None,
                "seconds_left": seconds_left, "scores": dict(self.scores), "you": self.human,
                "history": [dict(item) for item in self.history],
            }
            if self.state == "finished":
                result["finished"] = {"ref": self.id, "outcome": "finished", "points": self.scores[self.human],
                                      "effort": 0}
            return result
