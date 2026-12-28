# Voice-over script (draft)

Timecodes are video time (total 6:08). Lines sit in the silent gaps; the moments when sound plays are marked.

## 0. Title (0:00–0:06)

- 0:01 The audio equalizer: bass, midrange and treble.

## 1. Hook (0:06–0:34)

- 0:06 *(original plays 0:06.6–0:10.6)* Listen to this short melody.
- 0:11–0:24 *(three versions play at 0:11, 0:15.6, 0:20; stay silent or say between them)* Again... again... and once more.
- 0:25 It is the same recording every time. So what did I remove?
- 0:28 And how did I do it?

## 2. Sound is just numbers (0:34–1:04)

- 0:34 Let's zoom in on the recording.
- 0:39 Up close, the smooth wave is a row of separate points: samples of air pressure.
- 0:42 Each point is just a number. So sound is nothing but a long list of numbers,
- 0:48 forty-four thousand one hundred of them for every second.
- 0:53 Put the numbers back on the axis, connect them, and we get the wave again.
- 1:00 But looking at this wave, can you tell where the bass is? Not really.

## 3. Pure tones (1:04–1:42)

- 1:05 Here is the simplest possible sound: a pure tone. One frequency, a hundred vibrations per second. *(tone 1:05.6–1:08)*
- 1:11 A thousand per second sounds higher. *(tone 1:11.6–1:14)*
- 1:17 Five thousand, higher still. *(tone 1:17.6–1:20)*
- 1:22 Add these three together and the wave already looks more complicated. *(sum plays 1:24–1:26.6)*
- 1:29 Three tones are not enough for music. But take thousands of pure tones, each with its own loudness, and you can build any sound, including our melody.
- 1:36 The real question is the reverse one: given the mix, can we unmix it?

## 4. Fourier transform (1:42–3:41)

- 1:42 Start with one pure tone at 100 hertz, and wrap it around a circle.
- 1:46 Imagine a clock hand sweeping around the circle a fixed number of times per second. That number is the winding frequency.
- 1:50 At each moment, the value of the signal tells us how far from the centre to put a point along the hand. Negative values point the opposite way.
- 1:57 The red dot is the average position of all these points, their centre of mass. Here the points surround the centre evenly, so the dot stays in the middle.
- 2:07 Now change the winding frequency. When it reaches exactly 100 turns per second, every peak of the tone lands on the same side of the circle,
- 2:14 and the red dot moves away from the centre.
- 2:19 So every winding frequency gets a score: how far the dot is from the centre. For a pure tone, one peak at 100 hertz.
- 2:29 Now a mix of three tones: 100, 250 and 400 hertz.
- 2:35 The dot jumps away at 100, *(2:41)* at 250, *(2:47)* and at 400. The wave could not tell us what was inside. This picture can.
- 2:55 In the animation I swept the frequency continuously. A real recording is a finite list of N samples, so we only need whole numbers of turns over the whole recording: k equals zero, one, two and so on.
- 3:00 k turns over a recording of length T means a frequency of k over T hertz.
- 3:03 Here the signal is 0.08 seconds long, so the step is 12.5 hertz, and 100 hertz is k equals 8. At k equals 7 or 9 the dot sits exactly at the centre.
- 3:06 Our four-second melody at 44,100 samples per second has 176,400 samples, so the step is a quarter of a hertz.
- 3:15 Now the formula. Take the samples, put each one at the position of the hand, and average over all N samples: that is the red dot.
- 3:23 The discrete Fourier transform, X k, is the same sum without the division by N. So the red dot is X k over N, and the score is its absolute value.
- 3:28 That is the Fourier transform: how much of each frequency is inside.
- 3:35 Do this for our melody and we get its spectrum.

## 5. The spectrum (3:41–4:11)

- 3:41 Low frequencies are on the left, high on the right.
- 3:43 From 20 to 250 hertz is the bass: the kick drum and the bass line. *(plays 3:44–3:48)*
- 3:51 From 250 hertz to 4 kilohertz is the midrange: the melody and the chords. *(plays 3:52–3:56)*
- 3:59 Above 4 kilohertz is the treble: the hi-hats. *(plays 4:00–4:04)*
- 4:07 Now we can finally answer the question.

## 6. The equalizer (4:11–5:12)

- 4:12 Here is the whole recipe, in three steps.
- 4:15 Step one: take the Fourier transform of the wave. The list of samples becomes a spectrum.
- 4:21 Step two: multiply the spectrum by a mask. Where the mask is one, the frequency stays. Where it is zero, it disappears. To remove the bass, the mask is zero below 250 hertz and one above.
- 4:25 One practical detail. A perfectly sharp cut, the dashed line, makes the result ring. So the real mask rises smoothly from zero to one between about 220 and 280 hertz. The picture and the sound both use this smooth mask.
- 4:35 Step three: the inverse Fourier transform turns the new spectrum back into a wave. *(plays 4:40–4:44)*
- 4:45 That was version one: no bass.
- 4:48 For the midrange only the mask changes: zero between 250 hertz and 4 kilohertz. *(plays 4:52–4:56)*
- 5:00 And zero above 4 kilohertz removes the treble. *(plays 5:04–5:08)*

## 6b. The code (5:12–5:42)

- 5:12 In Python the same three steps take five lines.
- 5:14 rfft computes the spectrum: complex numbers, one for each k. rfftfreq tells us the frequency of each k in hertz.
- 5:20 The mask is an array of real numbers between zero and one, and we multiply every complex coefficient by it.
- 5:26 irfft transforms back.
- 5:31 Why is the result a real signal and not a complex one? For a real signal the negative frequencies mirror the positive ones as complex conjugates.
- 5:35 rfft keeps only the positive half, and irfft rebuilds the mirrored half. Because the mask is real, the symmetry survives, and the output is real.

## 7. Three sliders (5:42–6:08)

- 5:42 The mask does not have to be zero or one. Give each band its own slider.
- 5:48 *(music 5:48–6:03, sliders move; stay silent or speak over it)* More bass... no bass... no treble... less midrange.
- 6:02 An equalizer is multiplication in the frequency domain.
