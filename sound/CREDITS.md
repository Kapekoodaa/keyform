# Sound credits

The 104 edited WAVs in [the player](index.html) use 105 source files marked [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The collection combines physical recordings and designed effects. Stereo WAV describes the delivery format. Some sources were mono or compressed. The [manifest](bank.json) lists exact source filenames, original links, SHA-256 digests, cuts, filters, pitch, layer offsets, fades and levels. The [product sequence](product.json) uses the same masters.

- 53 WAV excerpts come from [FoleySet by Sunshiyu Wang and Alexander Lerch](https://zenodo.org/records/20735877), segmented and resampled from Freesound. The [companion repository](https://github.com/stephenbrade/foleyset-oneshot-examples) describes the CC0 collection.
- 43 edits use Freesound's public high-quality Ogg Vorbis preview streams. These are lossy sources. License information comes from Freesound or the linked [Openverse](https://openverse.org/) CC0 records in the manifest.
- Nine Ogg files come from Kenney's [Casino Audio](https://kenney.nl/assets/casino-audio) and [RPG Audio](https://kenney.nl/assets/rpg-audio) packs via the [Open Game SFX Index](https://github.com/Mcamento8/open-game-sfx-index/blob/main/SOURCES.md).

## Rebuilding the edits

Playback and rendering work offline from the distributed WAVs. To reproduce the edits from a local source cache, use the paths under `sources` in the manifest. Keep the FoleySet folder structure and name Ogg files by the manifest key. Each `via` field identifies the archive or exact stream. Install the optional `soundfile` decoder in the development environment. The tool verifies source hashes and compares the rebuilt WAVs to the distributed hashes. Archive versions and decoder changes can affect exact reproduction.

```sh
python scripts/remaster-sfx.py SOURCE_CACHE ../reconstructed
python scripts/sfx.py library ../player
```

## Source index

| Creator | Source | Used in |
| --- | --- | --- |
| 15HPanska_Ruttner_Jan | [Knock · FoleySet 03514](https://freesound.org/people/15HPanska_Ruttner_Jan/sounds/461674/) | [tap-a](library/tap-a.wav), [dock-a](library/dock-a.wav), [slide-b](library/slide-b.wav), [latch-a](library/latch-a.wav), [snap-b](library/snap-b.wav), [glass-b](library/glass-b.wav), [rubber-b](library/rubber-b.wav), [ceramic-b](library/ceramic-b.wav), [stretch-a](library/stretch-a.wav), [resonance-a](library/resonance-a.wav), [signature-a](library/signature-a.wav), [signature-b](library/signature-b.wav) |
| 190129_Tristan_Woolmington | [WoodBreak · FoleySet 09665](https://freesound.org/people/190129_Tristan_Woolmington/sounds/492478/) | [twig-b](library/twig-b.wav) |
| Alex_hears_things | [Whoosh_Simple_ER_SFX_4.wav](https://freesound.org/people/Alex_hears_things/sounds/521047/) | [whoosh-a](library/whoosh-a.wav), [scan-a](library/scan-a.wav), [dissolve-a](library/dissolve-a.wav), [riser-a](library/riser-a.wav) |
| Alex_hears_things | [Whoosh_Simple_ER_SFX_1.wav](https://freesound.org/people/Alex_hears_things/sounds/521044/) | [reverse-b](library/reverse-b.wav), [dissolve-b](library/dissolve-b.wav), [riser-b](library/riser-b.wav) |
| Alex_hears_things | [Whoosh_StutterMuted_ER_SFX_13.wav](https://freesound.org/people/Alex_hears_things/sounds/521050/) | [stream-a](library/stream-a.wav), [scan-a](library/scan-a.wav), [scan-b](library/scan-b.wav), [stretch-a](library/stretch-a.wav) |
| Anthousai | [CoinJingle · FoleySet 00345](https://freesound.org/people/Anthousai/sounds/336574/) | [grain-a](library/grain-a.wav) |
| Anthousai | [IceCube · FoleySet 00501](https://freesound.org/people/Anthousai/sounds/406119/) | [grain-b](library/grain-b.wav) |
| astriferal | [GlassDing · FoleySet 01488](https://freesound.org/s/516164/) | [confirm-b](library/confirm-b.wav), [glass-a](library/glass-a.wav), [ceramic-a](library/ceramic-a.wav) |
| audione | [Breath · FoleySet 00096](https://freesound.org/people/audione/sounds/108160/) | [breath-b](library/breath-b.wav) |
| AudioPapkin | [Sound Design Elements Whoosh SFX 011](https://freesound.org/people/AudioPapkin/sounds/812646/) | [whoosh-b](library/whoosh-b.wav), [reverse-a](library/reverse-a.wav) |
| basharov | [GlassDing · FoleySet 08521](https://freesound.org/people/basharov/sounds/406345/) | [ceramic-b](library/ceramic-b.wav), [resonance-b](library/resonance-b.wav) |
| bspiller5 | [PunchHit · FoleySet 02230](https://freesound.org/people/bspiller5/sounds/478155/) | [impact-b](library/impact-b.wav), [sub-b](library/sub-b.wav) |
| CVLTIV8R | [MetalClank · FoleySet 00977](https://freesound.org/people/CVLTIV8R/sounds/805727/) | [impact-b](library/impact-b.wav), [metal-a](library/metal-a.wav) |
| CVLTIV8R | [MetalClank · FoleySet 00435](https://freesound.org/s/805737/) | [metal-a](library/metal-a.wav) |
| CVLTIV8R | [MetalClank · FoleySet 01689](https://freesound.org/people/CVLTIV8R/sounds/805888/) | [metal-b](library/metal-b.wav) |
| deleted_user_4772965 | [MouseButtonClick · FoleySet 00551](https://freesound.org/people/deleted_user_4772965/sounds/256456/) | [mouse-b](library/mouse-b.wav) |
| DesignDean | [Minimal UI pack – pops clicks ticks.wav](https://freesound.org/people/DesignDean/sounds/538236/) | [tap-a](library/tap-a.wav), [tap-b](library/tap-b.wav), [toggle-b](library/toggle-b.wav), [select-a](library/select-a.wav), [select-b](library/select-b.wav), [confirm-a](library/confirm-a.wav), [error-a](library/error-a.wav), [suction-a](library/suction-a.wav) |
| dhallcomposer | [Looping Gentle Wind Ambience on an Open Desert Plain.wav](https://freesound.org/people/dhallcomposer/sounds/697217/) | [wind-b](library/wind-b.wav), [tension-b](library/tension-b.wav) |
| dotY21 | [Electric static interference sound](https://freesound.org/people/dotY21/sounds/347698/) | [grain-a](library/grain-a.wav), [glitch-a](library/glitch-a.wav), [glitch-b](library/glitch-b.wav), [stream-a](library/stream-a.wav), [stream-b](library/stream-b.wav), [scan-b](library/scan-b.wav) |
| dotY21 | [Digital Glitches](https://freesound.org/people/dotY21/sounds/349900/) | [glitch-a](library/glitch-a.wav), [stream-b](library/stream-b.wav) |
| dotY21 | [Glitch Corruption](https://freesound.org/people/dotY21/sounds/348585/) | [glitch-b](library/glitch-b.wav) |
| EverydayEldritch | [Breath · FoleySet 09773](https://freesound.org/people/EverydayEldritch.com/sounds/615047/) | [breath-a](library/breath-a.wav) |
| florianreichelt | [Wheat Field Ambience](https://freesound.org/people/florianreichelt/sounds/447810/) | [wind-a](library/wind-a.wav) |
| fons | [sphere110.70.wav](https://freesound.org/people/fons/sounds/108952/) | [tension-a](library/tension-a.wav), [resonance-b](library/resonance-b.wav) |
| Geoff-Bremner-Audio | [TapePeel · FoleySet 03517](https://freesound.org/people/Geoff-Bremner-Audio/sounds/791111/) | [peel-b](library/peel-b.wav) |
| giddster | [DrawerOpenClose · FoleySet 02191](https://freesound.org/people/giddster/sounds/414468/) | [slide-a](library/slide-a.wav) |
| giddster | [Drip · FoleySet 00379](https://freesound.org/people/giddster/sounds/386437/) | [drop-b](library/drop-b.wav) |
| Groovy_Studio | [Knob · FoleySet 02192](https://freesound.org/people/Groovy_Studio/sounds/717428/) | [dial-a](library/dial-a.wav), [dial-b](library/dial-b.wav) |
| harrisonlace | [pleasant_UI_trill](https://freesound.org/people/harrisonlace/sounds/753819/) | [signature-b](library/signature-b.wav) |
| itinerantmonk108 | [City night rain stereo 1.wav](https://freesound.org/people/itinerantmonk108/sounds/573204/) | [distant-b](library/distant-b.wav), [rain-b](library/rain-b.wav) |
| jackieAZ | [Soft Two-Finger Snap](https://freesound.org/people/jackieAZ/sounds/388958/) | [tap-a](library/tap-a.wav), [snap-a](library/snap-a.wav) |
| jackmichaelking | [Gentle ocean waves fizzing bubbles.WAV](https://freesound.org/people/jackmichaelking/sounds/518669/) | [tide-b](library/tide-b.wav) |
| jhumbucker | [Ocean waves close up](https://freesound.org/people/jhumbucker/sounds/193786/) | [tide-a](library/tide-a.wav) |
| jim-ph | [keyboard5.wav](https://freesound.org/people/jim-ph/sounds/194799/) | [key-b](library/key-b.wav) |
| Joao_Janz | [ClothMovement · FoleySet 00795](https://freesound.org/people/Joao_Janz/sounds/493379/) | [slide-a](library/slide-a.wav), [whoosh-b](library/whoosh-b.wav), [reverse-a](library/reverse-a.wav) |
| Joao_Janz | [ClothMovement · FoleySet 01935](https://freesound.org/people/Joao_Janz/sounds/493504/) | [whoosh-a](library/whoosh-a.wav), [whip-b](library/whip-b.wav), [suction-b](library/suction-b.wav) |
| Joao_Janz | [ClothMovement · FoleySet 01660](https://freesound.org/people/Joao_Janz/sounds/493451/) | [whoosh-a](library/whoosh-a.wav), [suction-a](library/suction-a.wav) |
| Joao_Janz | [Swing 1_9](https://freesound.org/people/Joao_Janz/sounds/485275/) | [whip-a](library/whip-a.wav) |
| Joao_Janz | [ClothMovement · FoleySet 04242](https://freesound.org/people/Joao_Janz/sounds/493420/) | [whip-a](library/whip-a.wav) |
| Joao_Janz | [Wooden Stick Swing 1_3](https://freesound.org/people/Joao_Janz/sounds/485276/) | [whip-b](library/whip-b.wav), [suction-b](library/suction-b.wav) |
| Joao_Janz | [Magazine · FoleySet 00618](https://freesound.org/people/Joao_Janz/sounds/552524/) | [impact-a](library/impact-a.wav), [wood-a](library/wood-a.wav), [rubber-b](library/rubber-b.wav), [ceramic-a](library/ceramic-a.wav) |
| Joao_Janz | [Magazine · FoleySet 01471](https://freesound.org/people/Joao_Janz/sounds/552207/) | [stamp-a](library/stamp-a.wav) |
| Joao_Janz | [Magazine · FoleySet 01614](https://freesound.org/people/Joao_Janz/sounds/552267/) | [paper-a](library/paper-a.wav) |
| Joao_Janz | [Magazine · FoleySet 01978](https://freesound.org/people/Joao_Janz/sounds/552133/) | [paper-b](library/paper-b.wav) |
| Joao_Janz | [ClothMovement · FoleySet 06096](https://freesound.org/people/Joao_Janz/sounds/493440/) | [fabric-a](library/fabric-a.wav) |
| Joao_Janz | [ClothMovement · FoleySet 00597](https://freesound.org/people/Joao_Janz/sounds/493377/) | [fabric-b](library/fabric-b.wav) |
| Joao_Janz | [ClothRubbing · FoleySet 02261](https://freesound.org/people/Joao_Janz/sounds/493294/) | [cloth-a](library/cloth-a.wav) |
| Joao_Janz | [ClothRubbing · FoleySet 01407](https://freesound.org/people/Joao_Janz/sounds/493272/) | [cloth-b](library/cloth-b.wav) |
| Joao_Janz | [SingleStep · FoleySet 01409](https://freesound.org/people/Joao_Janz/sounds/571951/) | [sand-a](library/sand-a.wav) |
| Kenney | [die throw 1](https://kenney.nl/assets/casino-audio) | [dock-a](library/dock-a.wav), [rubber-a](library/rubber-a.wav), [scatter-a](library/scatter-a.wav) |
| Kenney | [chips collide 1](https://kenney.nl/assets/casino-audio) | [dock-b](library/dock-b.wav) |
| Kenney | [card fan 1](https://kenney.nl/assets/casino-audio) | [dial-a](library/dial-a.wav) |
| Kenney | [metalClick](https://kenney.nl/assets/rpg-audio) | [latch-b](library/latch-b.wav) |
| Kenney | [card slide 1](https://kenney.nl/assets/casino-audio) | [stamp-a](library/stamp-a.wav) |
| Kenney | [bookPlace1](https://kenney.nl/assets/rpg-audio) | [stamp-b](library/stamp-b.wav) |
| Kenney | [chip lay 1](https://kenney.nl/assets/casino-audio) | [stamp-b](library/stamp-b.wav) |
| Kenney | [metalLatch](https://kenney.nl/assets/rpg-audio) | [metal-b](library/metal-b.wav) |
| Kenney | [dice throw 1](https://kenney.nl/assets/casino-audio) | [rubber-b](library/rubber-b.wav), [scatter-a](library/scatter-a.wav) |
| Kolombooo | [Button click](https://freesound.org/people/Kolombooo/sounds/629020/) | [toggle-b](library/toggle-b.wav) |
| Kragnour | [MouseButtonClick · FoleySet 03608](https://freesound.org/people/Kragnour/sounds/474802/) | [mouse-a](library/mouse-a.wav) |
| kurumik | [1968 Praktica Super TL Camera Shutter 03](https://freesound.org/people/kurumik/sounds/871470/) | [shutter-b](library/shutter-b.wav) |
| kyles | [DrawerOpenClose · FoleySet 01510](https://freesound.org/people/kyles/sounds/452611/) | [wood-b](library/wood-b.wav) |
| kyles | [room tone large empty bass hum rumble mosque.flac](https://freesound.org/people/kyles/sounds/451616/) | [room-b](library/room-b.wav), [distant-a](library/distant-a.wav) |
| kyles | [WoodBreak · FoleySet 03130](https://freesound.org/people/kyles/sounds/452570/) | [twig-a](library/twig-a.wav) |
| leonelmail | [Room Tone Apartment Small Bachelor](https://freesound.org/people/leonelmail/sounds/329568/) | [room-a](library/room-a.wav) |
| magnuswaker | [Energy Riser](https://freesound.org/people/magnuswaker/sounds/522095/) | [stretch-b](library/stretch-b.wav) |
| MATUSTRM | [UI_Confirm](https://freesound.org/people/MATUSTRM/sounds/836200/) | [select-a](library/select-a.wav) |
| MrFossy | [TapePeel · FoleySet 00586](https://freesound.org/people/MrFossy/sounds/590316/) | [peel-a](library/peel-a.wav) |
| MrFossy | [TapePeel · FoleySet 04126](https://freesound.org/people/MrFossy/sounds/590307/) | [stretch-a](library/stretch-a.wav) |
| MTJohnson | [Drip · FoleySet 01171](https://freesound.org/people/MTJohnson/sounds/444420/) | [drop-a](library/drop-a.wav) |
| NatBon | [Zaphirchimeslong.wav](https://freesound.org/people/NatBon/sounds/556153/) | [dissolve-a](library/dissolve-a.wav) |
| neverak | [SwitchToggle · FoleySet 02426](https://freesound.org/people/neverak/sounds/708606/) | [snap-b](library/snap-b.wav) |
| newlocknew | [MAGShim_Atonal Crystal Chime Transition.Short x20_EM](https://freesound.org/people/newlocknew/sounds/773403/) | [dissolve-b](library/dissolve-b.wav) |
| nickmaysoundmusic | [suburban_ambience_windy_distant_traffic_rustles_town_city_nature_reserve.wav](https://freesound.org/people/nickmaysoundmusic/sounds/460114/) | [distant-a](library/distant-a.wav) |
| Nox_Sound | [SingleStep · FoleySet 01304](https://freesound.org/people/Nox_Sound/sounds/564893/) | [sand-b](library/sand-b.wav) |
| OneKellyOrdered | [ButtonPress · FoleySet 01840](https://freesound.org/people/OneKellyOrdered/sounds/624637/) | [dock-b](library/dock-b.wav), [latch-a](library/latch-a.wav) |
| pbharri | [Knock · FoleySet 02590](https://freesound.org/people/pbharri/sounds/426372/) | [dock-b](library/dock-b.wav), [stamp-a](library/stamp-a.wav), [wood-b](library/wood-b.wav) |
| PivanlaDbrouille | [room tone house plane tram car neighborhood](https://freesound.org/people/PivanlaDbrouille/sounds/407423/) | [distant-b](library/distant-b.wav), [tension-a](library/tension-a.wav) |
| qubodup | [User Interface Elegant Wooden Confirmation Sound](https://freesound.org/people/qubodup/sounds/822568/) | [select-b](library/select-b.wav) |
| Ralph0o7 | [Flashlight Switch Click](https://freesound.org/people/Ralph0o7/sounds/690300/) | [toggle-a](library/toggle-a.wav), [error-b](library/error-b.wav) |
| RealSquink | [DrawerOpenClose · FoleySet 02585](https://freesound.org/people/RealSquink/sounds/787711/) | [slide-b](library/slide-b.wav) |
| Reg1n0ld | [Trailer Sub.wav](https://freesound.org/people/Reg1n0ld/sounds/500659/) | [sub-b](library/sub-b.wav) |
| Rizzard | [Riser](https://freesound.org/people/Rizzard/sounds/561207/) | [riser-a](library/riser-a.wav) |
| Rob_Marion | [GASP_UI_Confirm.wav](https://freesound.org/people/Rob_Marion/sounds/542044/) | [confirm-a](library/confirm-a.wav) |
| SamuelGremaud | [Knock · FoleySet 00637](https://freesound.org/people/SamuelGremaud/sounds/426736/) | [latch-b](library/latch-b.wav), [wood-a](library/wood-a.wav) |
| soundsofscienceupf | [ButtonPress · FoleySet 02384](https://freesound.org/people/soundsofscienceupf/sounds/488104/) | [dock-a](library/dock-a.wav), [dial-a](library/dial-a.wav), [dial-b](library/dial-b.wav), [snap-a](library/snap-a.wav) |
| StavSounds | [Keyboard_Tactile_8](https://freesound.org/people/StavSounds/sounds/766639/) | [tap-b](library/tap-b.wav), [key-a](library/key-a.wav) |
| steaq | [Robo Nope (16bit flac)](https://freesound.org/people/steaq/sounds/594210/) | [error-b](library/error-b.wav) |
| stevielematt | [IceCube · FoleySet 00336](https://freesound.org/people/stevielematt/sounds/707813/) | [scatter-a](library/scatter-a.wav), [grain-b](library/grain-b.wav) |
| Sub-d | [Emin 9 guitar chord interup.wav](https://freesound.org/people/Sub-d/sounds/46992/) | [resolve-b](library/resolve-b.wav) |
| tbsounddesigns | [GlassDing · FoleySet 04496](https://freesound.org/people/tbsounddesigns/sounds/530235/) | [confirm-b](library/confirm-b.wav), [resonance-a](library/resonance-a.wav) |
| tbsounddesigns | [GlassDing · FoleySet 08137](https://freesound.org/people/tbsounddesigns/sounds/530243/) | [reverse-b](library/reverse-b.wav), [glass-a](library/glass-a.wav), [resonance-a](library/resonance-a.wav), [resolve-a](library/resolve-a.wav), [signature-a](library/signature-a.wav) |
| tec_studio | [CoinJingle · FoleySet 05934](https://freesound.org/people/tec_studio/sounds/362759/) | [ceramic-a](library/ceramic-a.wav), [ceramic-b](library/ceramic-b.wav) |
| ticr2 | [CoinJingle · FoleySet 00467](https://freesound.org/people/ticr2/sounds/560025/) | [scatter-b](library/scatter-b.wav) |
| toddcircle | [PunchHit · FoleySet 04593](https://freesound.org/people/toddcircle/sounds/442344/) | [toggle-a](library/toggle-a.wav), [impact-a](library/impact-a.wav), [sub-a](library/sub-a.wav), [rubber-a](library/rubber-a.wav) |
| Tonik1105 | [Contarex camera shutter.wav](https://freesound.org/people/Tonik1105/sounds/520684/) | [shutter-a](library/shutter-a.wav) |
| tyballer92 | [Soft Synth Pad Chord Progression 95 bpm](https://freesound.org/people/tyballer92/sounds/449742/) | [bloom-b](library/bloom-b.wav), [resolve-a](library/resolve-a.wav) |
| Vrymaa | [PunchHit · FoleySet 01461](https://freesound.org/people/Vrymaa/sounds/753427/) | [stamp-b](library/stamp-b.wav) |
| wasserbjorn | [GlassDing · FoleySet 00805](https://freesound.org/people/wasserbjorn/sounds/761135/) | [glass-b](library/glass-b.wav) |
| waveplaySFX | [(Synth) ambient key](https://freesound.org/people/waveplaySFX/sounds/223835/) | [bloom-a](library/bloom-a.wav) |
| Wax_vibe | [Cinematic impact.wav](https://freesound.org/people/Wax_vibe/sounds/546622/) | [impact-a](library/impact-a.wav), [impact-b](library/impact-b.wav), [sub-a](library/sub-a.wav) |
| XfiXy8 | [Sword · FoleySet 04271](https://freesound.org/people/XfiXy8/sounds/467291/) | [blade-a](library/blade-a.wav) |
| xkeril | [Bright riser](https://freesound.org/people/xkeril/sounds/609765/) | [riser-b](library/riser-b.wav), [tension-b](library/tension-b.wav) |
| xkeril | [Sword · FoleySet 05729](https://freesound.org/people/xkeril/sounds/815765/) | [blade-b](library/blade-b.wav) |
| y_ltr27 | [Smooth rain (stereo).WAV](https://freesound.org/people/y_ltr27/sounds/556403/) | [rain-a](library/rain-a.wav) |
