# The Forgotten Lab — ML Quest

Original pixel-art 2D platformer: keyboard A/D or arrows, Space/W/Up jump, touch movement and jump. Ten original levels, each with three relics, distinct platform layouts, palettes and progressively wider gaps. Three relics unlock each portal. Falling respawns the player and preserves relics. Original synthesized victory jingle, confetti and explicit Enter my portfolio / Play again choice after level 10; mute, replay and direct access provided. All art is drawn in Canvas; no copied sprites or soundtrack. Pure fixed-step physics tests and desktop/mobile browser checks. No external game assets or dependencies. Existing AI Studio and CV withdrawal unchanged.

Sound update: original Web Audio jump, landing, relic, portal, falling, restart and victory cues. Browser audio unlock occurs on a keyboard/touch gesture; the mute control cancels scheduled voices. Falling shows an 850 ms respawn message and counter; relics persist. Unit tests cover audio scheduling and browser QA checks actual cue scheduling during a fall and victory (not physical speaker output).

Campaign tests verify all ten routes in the real physics module. Browser QA plays the full campaign, checks level transitions and final choice. Restart level restarts only the current level; Play again restarts the campaign. Skip remains available at every level.
