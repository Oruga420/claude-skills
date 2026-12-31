# Fun mechanics | design and judging cards

Source: the card series "Game Mechanics That Make Games Fun" by @Aiazujeta, supplied by the user as images on 2026-12-30. Paraphrased, with credit; the original pages are not bundled. The series has 20 cards. This set is complete with 1 to 16: the user chose to leave 17 to 20 out.

The numbers are the author's starting values, not measurements. Put them in the plan as tuneable values and confirm them by playtest.

## When designing (plan or build)

1. Name the feeling the loop lacks, then use the picker below.
2. Choose one core mechanic and at most two that support it. Zero is valid if the loop already works. Never add cards to fill a quota or widen the slice.
3. For each one, write in the plan: card number, the player decision it creates, build rules, starting values, and how its trap is avoided.
4. Turn its check into an acceptance test.

| The loop lacks | Cards |
|---|---|
| Decisions with tension | 1 Risk and Reward, 2 Press Your Luck, 8 One Resource, Two Uses |
| Rhythm and mastery | 3 Combo Meter, 4 Perfect Timing, 9 Telegraphed Danger |
| Variety between runs | 5 Pick One of Three, 6 Synergy, 7 Hard Counters, 15 Surprise Reward |
| Peaks and a climax | 10 Power Spike, 12 Closing Space |
| Close matches | 11 Comeback, 12 Closing Space |
| A reason to retry | 13 So Close, 14 Instant Retry, 16 Race Your Ghost |

## When judging (review, or before the gate)

- Identify the cards the plan uses, even if it does not name them. Judge only those; a missing card is not a finding.
- Run each card's trap and check against the rules written in the plan, and quote the relevant line. A trap that is present is a `loop` concern, or `controls` for cards 4 and 9. Set its priority by how much it damages the core loop.
- If the 60 second simulation has no interesting decision, propose one card as the fix, with its smallest version.
- Check combinations. A combo meter (3) with long enemy recoveries (9) can expire unfairly; a comeback (11) can cancel the stake of a bet (2).
- Naming a card is not evidence that the game is fun. That still needs a human playtest.

## The cards

### 1. Risk and Reward
- **Idea:** the dangerous choice pays more than the safe one.
- **Build:** always keep a safe route that finishes the level; put the prize beside the danger; show both before the player commits.
- **Start with:** risky route is faster and holds about 3x the reward.
- **Seen in:** Burnout, where driving into oncoming traffic fills the boost.
- **Trap:** the risk pays so much that the safe route is never worth taking.
- **Check:** both routes finish the level, the danger is visible before the choice, and playtesters do not all take the same one.

### 2. Press Your Luck
- **Idea:** keep what you have, or bet all of it on one more step.
- **Build:** an unbanked pot where each step is worth more than the last; one bank button, always available; a hit before banking loses the whole pot.
- **Start with:** a pot that doubles, such as 10, 20, 40, 80, 160.
- **Seen in:** Tony Hawk's Pro Skater, where a landed combo counts and a bail loses it.
- **Trap:** banking automatically, which removes the decision.
- **Check:** banking works at any moment, never happens by itself, and a hit sets the unbanked pot to zero.

### 3. The Combo Meter
- **Idea:** reward not stopping. A timer runs down and every hit refills it.
- **Build:** each hit refills the timer and raises the multiplier; at zero the combo ends; make the streak loud with bigger numbers, brighter colours and rising pitch.
- **Start with:** a 2 second timer.
- **Seen in:** Devil May Cry, where style rank climbs with variety and falls when you are hit.
- **Trap:** one repeated move keeps the combo alive forever.
- **Check:** repeating a single move does not sustain the combo indefinitely.

### 4. Perfect Timing
- **Idea:** a much bigger reward for pressing at exactly the right moment.
- **Build:** normal timing still gives a good result; add a small perfect window; celebrate it with a flash, its own sound and a clear bonus.
- **Start with:** 100 ms (range 80 to 120 ms) and 3x the effect.
- **Seen in:** Sekiro, where a deflect as the blade lands breaks the enemy's balance.
- **Trap:** hiding the cue. Nobody can time what they cannot see or hear.
- **Check:** the cue is perceivable before the window opens, and the game can be finished with normal timing only.

### 5. Pick One of Three
- **Idea:** offer three good upgrades and keep one, so each run becomes the player's own.
- **Build:** pause the action; show three random options; the other two are gone; prefer new behaviour over small number bumps.
- **Start with:** one choice after each level, never three of the same type.
- **Seen in:** Slay the Spire, where most fights end with a choice of three cards.
- **Trap:** one option is always the best, so there is no choice.
- **Check:** no option dominates the pick log, and each one changes how the player acts.

### 6. Synergy
- **Idea:** two weak things become something ridiculous together, and players feel they broke the game.
- **Build:** give every item one or two tags; make items react to tags; multiply some effects instead of only adding; let a few combos go wild.
- **Start with:** at least a third of the upgrades react to other tags. Card example: 10 and 15 damage alone, 80 together.
- **Seen in:** Balatro, where some jokers add to the score and others multiply it.
- **Trap:** balancing until nothing is ever overpowered.
- **Check:** list at least one pair whose combined result clearly beats the sum of its parts.

### 7. Hard Counters
- **Idea:** every strong thing is weak to something else, so players keep adapting.
- **Build:** three types in a loop, each beating one and losing to one; shape and colour announce the counter; spawn mixed groups.
- **Start with:** fast reaches ranged, ranged outranges heavy, heavy survives fast.
- **Seen in:** Pokémon, with Water, Fire and Grass.
- **Trap:** counters so strong that the fight is decided before it starts.
- **Check:** no single weapon or type clears every group, and a skilled player can still win from the weak side.

### 8. One Resource, Two Uses
- **Idea:** the same scarce resource pays for two things the player badly needs.
- **Build:** merge two resources, such as healing and special attacks; keep it scarce; earn it by playing well.
- **Start with:** the player can usually afford only one of the two; hitting enemies refills it.
- **Seen in:** Hollow Knight, where Soul heals or casts spells and is earned by attacking.
- **Trap:** refilling it for free over time, so players hide and wait.
- **Check:** waiting does not refill it, and playtesters spend it on both uses.

### 9. Telegraphed Danger
- **Idea:** warn before every attack, so a hit player blames themselves and tries again.
- **Build:** three parts: a wind-up with its own pose and sound, a fast strike, and a recovery where the enemy is open.
- **Start with:** 0.6 s wind-up, 0.1 s strike, 0.8 s recovery.
- **Seen in:** Punch-Out!!, where every opponent gives the punch away first.
- **Trap:** using the same wind-up for two different attacks too early in the game.
- **Check:** every attack has a distinct wind-up, and the recovery lasts long enough to land a hit.

### 10. The Power Spike
- **Idea:** make players feel weak, then unstoppable for a few seconds.
- **Build:** build pressure first with enemies that chase; flip the roles so the hunters run; end on a visible countdown.
- **Start with:** a rare 10 second power-up, a music change and a warning in the last 3 seconds.
- **Seen in:** Pac-Man, where one pellet makes the ghosts run.
- **Trap:** handing it out so often that strong becomes normal.
- **Check:** there is pressure before each spike, and its end is announced.

### 11. The Comeback
- **Idea:** help whoever is losing, so everyone believes they can still win.
- **Build:** measure the gap by distance, score or lives; hand out a chance, not a win; fade the help as they catch up.
- **Start with:** item quality tied to distance from the leader, and no help once the race is close.
- **Seen in:** Mario Kart, where last place gets the best items.
- **Trap:** slowing the leader for no visible reason. It feels like cheating.
- **Check:** help drops to zero as the gap closes, never guarantees a win, and any effect on the leader has a visible cause.

### 12. The Closing Space
- **Idea:** shrink the safe area over time so players meet and every match builds to a finish.
- **Build:** start wide to allow exploring; shrink in announced steps; end in a tiny space.
- **Start with:** five steps, the next zone shown 30 seconds early, and outside damage that rises each step.
- **Seen in:** Fortnite, where the storm turns an island into one small fight.
- **Trap:** closing so fast that players die to the zone and not to each other.
- **Check:** log causes of death; the zone is not the main one.

### 13. So Close
- **Idea:** show players how near they were when they lost. "Almost" is why they retry.
- **Build:** track distance, boss health or time; on the lose screen show one bar with where they died, their best attempt and the goal.
- **Start with:** the retry button directly under the bar.
- **Seen in:** Cuphead, where a boss that beats you shows how far you got.
- **Trap:** faking the near miss. Players notice and stop trusting the game.
- **Check:** the bar matches the logged progress for a run that ended early and one that ended late.

### 14. Instant Retry
- **Idea:** hard games stay fun when failing is quick.
- **Build:** no menu, loading or confirmation; restart close to the failure; reset positions and state in memory without reloading the scene.
- **Start with:** one button, back in control in under 1 second.
- **Seen in:** Super Meat Boy, where you run again before you can get annoyed.
- **Trap:** a slow death animation nobody can skip.
- **Check:** time from death to control is under 1 second, and ten restarts in a row begin from the identical state.

### 15. The Surprise Reward
- **Idea:** most rewards are small and a few are huge. Not knowing is the fun part.
- **Build:** always give something; make the big one rare; build up the reveal.
- **Start with:** about 5% (1 in 20), a guaranteed big one after 30 chests, and 2 seconds of suspense.
- **Seen in:** Vampire Survivors, where a chest can hold one, three or five upgrades.
- **Trap:** selling the surprise for real money. The author's words: "That is gambling, not fun."
- **Check:** no empty chest, the guarantee fires in a seeded simulation, and no paid path reaches the random reward.

### 16. Race Your Ghost
- **Idea:** compete with your own best run. The opponent is always exactly good enough.
- **Build:** record position and rotation over time; replay it see-through with no collision; show the time gap live.
- **Start with:** 20 samples per second and a gap label such as "0.4 s ahead".
- **Seen in:** Trackmania, where you restart again and again to beat a ghost by a hair.
- **Trap:** offering only the world record, which most players will never get near.
- **Check:** the ghost never blocks the player, it finishes at the recorded time, and the personal best is the default rival.
