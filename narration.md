# The Audio Equalizer

English narration and captions. Each cue starts at the given video time.
A dash marks a listening break.

## Sound as numbers

- 0:01 How does an equalizer change the sound of a recording?
- 0:06 Listen to this melody.
- 0:11 Now listen to three versions of the same recording.
- 0:17 Which sounds have disappeared?
- 0:24 We removed a different range of frequencies each time.
- 0:29 How can we do that with just a list of numbers?
- 0:34 Let's zoom in on the sound wave.
- 0:39 Each dot is a sample, a measurement of pressure at one instant.
- 0:45 We store 44,100 of these numbers for every second of sound.
- 0:52 Put the numbers back in order and the wave takes shape again.
- 0:59 Can you spot the bass in this wave?

## Pure tones

- 1:04 Start with a pure tone at 100 vibrations per second.
- 1:10 At 1,000 vibrations per second, the pitch rises.
- 1:16 At 5,000, it rises again.
- 1:22 Add the three tones and listen to the result.
- 1:28 Even three sine waves make a complicated pattern.
- 1:33 Many more can reproduce a whole melody.
- 1:37 Can we recover the individual frequencies from the mix?

## The Fourier transform

- 1:42 To turn down the bass, we need to know how much is there.
- 1:45 Let's mix three tones with known amplitudes.
- 1:48 Remember the settings. One, point seven and point five.
- 1:51 Now all we have is the mix. Can we recover those numbers?
- 1:55 Start with 100 hertz. The other tones should contribute zero.
- 1:59 Could we just add up the samples of the bass tone?
- 2:02 Each peak cancels a trough.
- 2:05 Draw a 100 hertz sine to show where we expect each trough.
- 2:09 Flip the sign there, so a trough counts just as much as a peak.
- 2:13 At a zero crossing, changing the amplitude has no effect.
- 2:17 Let's give each sample the weight shown by the yellow wave.
- 2:21 Multiplying by minus one flips the sign. Half gives half weight.
- 2:25 For a perfect match we get a sine squared. Its average is one half.
- 2:28 Double that average to get our original amplitude of one.
- 2:31 What would the same test give us for 250 hertz?
- 2:35 Ten milliseconds later, the yellow wave repeats. The blue one flips.
- 2:39 The two contributions cancel, pair by pair.
- 2:42 Back to the mix. Weighting a sum gives the sum of the weighted parts.
- 2:47 Each test fits a whole number of cycles into forty milliseconds.
- 2:51 At 100 hertz only the bass contributes. We get one.
- 2:54 At 250 hertz the other two tones cancel out of the average.
- 2:58 That leaves point seven, just as we set it.
- 3:01 At 400 hertz we recover point five.
- 3:05 All three settings are back. What assumption did we make?
- 3:08 But what if the same tone starts a little earlier?
- 3:13 Watch the blue peaks slide past the yellow ones.
- 3:18 A quarter cycle apart, the two waves score zero.
- 3:24 Try a cosine instead. It starts at its peak.
- 3:29 Now the blue and green waves line up perfectly.
- 3:34 Treat the two scores as the sides of a right triangle.
- 3:39 Its longest side measures strength, regardless of starting phase.
- 3:44 How do we write twice the average as a formula?
- 3:48 The integral adds signed areas. Dividing by T gives the average.
- 3:52 Euler's formula lets us write both tests together.
- 3:57 This single complex number keeps both results.
- 4:04 A computer works with samples instead of a continuous curve.
- 4:09 For each frequency we add up the weighted samples.
- 4:13 In four seconds, one extra cycle means a quarter of a hertz.
- 4:17 What do we lose if we keep only the strength?

## Phase

- 4:21 Listen to the melody again.
- 4:27 Now play exactly the same samples in reverse.
- 4:33 Compare the magnitudes of their Fourier coefficients.
- 4:38 The curves coincide. Why do the recordings sound different?
- 4:42 Each coefficient is a complex number.
- 4:47 Its length gives the magnitude. Its angle gives the phase.
- 4:51 Reverse the sample order and substitute N minus one minus n in the sum.
- 4:57 For real samples this conjugates the coefficient and rotates it.
- 5:02 Both operations preserve length.

## The spectrum

- 5:06 Low frequencies are on the left, high ones on the right.
- 5:10 Listen to the kick and bass line below 250 hertz.
- 5:16 The midrange carries much of the melody and chords.
- 5:24 Above four kilohertz we hear the hi-hats.
- 5:31 How did we separate these bands?

## The equalizer

- 5:36 We can change the balance in three steps.
- 5:40 First, transform the samples into a spectrum.
- 5:46 Second, multiply each coefficient by a gain.
- 5:50 Zero removes a frequency. One leaves it unchanged.
- 5:55 Our bass cut rises gradually from zero to one.
- 6:00 Third, use the inverse transform to recover a wave.
- 6:05 Listen to the result without bass.
- 6:11 Now suppress the middle band instead.
- 6:17 The low and high frequencies remain.
- 6:23 Finally, remove the treble.
- 6:29 Listen for the missing hi-hats.

## Ringing and the Gibbs phenomenon

- 6:36 Why did we use a smooth transition?
- 6:41 Consider a filter that passes every frequency below a cutoff.
- 6:46 Its inverse transform integrates rotating vectors across that band.
- 6:52 The result is a sinc function, with ripples on both sides.
- 6:58 These ripples extend far beyond the central peak.
- 7:01 Apply this filter to a signal that jumps from zero to one.
- 7:06 Watch the first peak as we raise the cutoff.
- 7:11 The ripples move closer to the jump.
- 7:16 Yet the overshoot stays close to nine percent of the jump.
- 7:21 Now soften the edge of the frequency mask.
- 7:26 The ripples shrink, at the cost of a wider transition band.
- 7:31 This is why our equalizer uses a gradual crossover.

## Python and sliders

- 7:37 Here are the three steps in Python.
- 7:40 The real FFT gives complex coefficients for nonnegative frequencies.
- 7:45 The frequency array tells us where to apply the mask.
- 7:50 Multiply the coefficients and transform back.
- 7:55 Why does the result stay real?
- 7:59 Negative frequencies mirror positive ones by complex conjugation.
- 8:03 The inverse real FFT restores that symmetry.
- 8:07 Now let each band have its own slider.
- 8:13 Follow the bass as we boost it, then turn it down.
- 8:19 The treble drops too. Then we reduce the midrange.
- 8:26 Each slider changes the gain in one frequency range.

## White noise

- 8:33 Listen for the hiss behind the words.
- 8:35 -
- 8:42 White noise spreads across the spectrum. One narrow cut won't help.
- 8:47 We split the recording into short, overlapping windows.
- 8:51 A sample of noise alone tells us how strong the hiss is in each band.
- 8:56 We reduce weak components and turn the spectrum back into sound.
- 8:59 Before filtering.
- 9:01 -
- 9:06 After filtering. Listen to the pauses between words.
- 9:10 -

## Selective suppression

- 9:15 Can you hear two different signals behind the voice?
- 9:17 -
- 9:24 We trained a small neural network on synthetic alarms and bells.
- 9:29 It uses five frequency bands to score both sounds in each window.
- 9:34 Red marks paired alarm pulses. Green marks a fading bell.
- 9:39 Both sounds share a frequency. A permanent cut would affect both.
- 9:43 We apply the filter only when the network detects the alarm.
- 9:47 Original mix.
- 9:49 -
- 9:54 Alarm suppressed. Listen for the two bells.
- 9:58 -
