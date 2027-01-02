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

- 1:42 To find a 100 hertz tone, look for a pattern that repeats every 10 milliseconds.
- 1:46 We want to see whether successive cycles reinforce each other.
- 1:50 Imagine a clock that starts over every 10 milliseconds.
- 1:54 Bend the time axis into a circle. Now 0 and 10 mark the same spot.
- 1:58 The purple hand tells time. The green point shows the wave's height along it.
- 2:01 A quarter turn later the wave crosses zero. The point returns to the centre.
- 2:05 Half a turn puts the hand on the left. A negative height sends the point right.
- 2:09 After a full turn the next peak lands exactly on the first.
- 2:12 Do the points favour one side? Their average tells us.
- 2:15 They pull to the right, so the red dot moves away from the centre.
- 2:18 Try a slower clock. At 50 turns per second, one turn takes 20 milliseconds.
- 2:22 Peaks now land on opposite sides. Their pulls cancel.
- 2:26 Back to 100 turns per second. The same sound now draws a different shape.
- 2:31 Every peak lands on the right, and so does every trough.
- 2:36 We can test a frequency even when the peaks are hard to see in a mix.
- 2:42 Let's measure how far the red dot moves from the centre.
- 2:46 Plot that distance for each speed. One tone gives one main peak.
- 2:52 Now try a mixture. Can we recover all three tones?
- 2:58 At 100 hertz the red dot moves out. The graph rises.
- 3:04 It moves out again at 250 hertz.
- 3:09 And again at 400. Each peak tells us where to adjust the sound.
- 3:14 Which speeds should a computer test?
- 3:18 Choose speeds that complete a whole number of turns in the clip.
- 3:22 Call that number k. Divide by the duration T to get turns per second.
- 3:26 Eight turns in 0.08 seconds gives 100 hertz.
- 3:30 In four seconds, one extra turn changes the frequency by a quarter hertz.
- 3:36 Let's write the red dot's position using the steps we just saw.
- 3:40 Each x with index n is a signed height on the wave.
- 3:44 The exponential is a unit arrow pointing along the clock hand.
- 3:48 Multiplying by the height stretches the arrow or flips it for a negative sample.
- 3:52 Add the arrows and divide by the sample count to find their average.
- 3:56 Leave out that division and we have the discrete Fourier transform.
- 4:01 Each coefficient stores both the length and direction of the sum.
- 4:06 Divide its length by N to get the distance we plotted.
- 4:11 Repeat this for the melody and we get its spectrum.
- 4:16 What do we lose if we keep only the distance?

## Phase

- 4:21 Listen to the melody again.
- 4:27 Now play exactly the same samples in reverse.
- 4:33 Compare the magnitudes of their Fourier coefficients.
- 4:38 The curves coincide. Why do the recordings sound different?
- 4:42 Each coefficient is a complex number.
- 4:47 Its length gives the magnitude. Its angle gives the phase.
- 4:51 The same bar heights could describe either recording. Which one should play?
- 4:57 Our equalizer keeps each angle and changes the length.
- 5:01 The inverse transform needs both to put the sound back together.

## The spectrum

- 5:06 These bars show only lengths. We keep the angles too.
- 5:10 Listen to the kick and bass line below 250 hertz.
- 5:16 The midrange carries much of the melody and chords.
- 5:24 Above four kilohertz we hear the hi-hats.
- 5:31 How did we separate these bands?

## The equalizer

- 5:36 We can change the balance in three steps.
- 5:40 First, transform the samples into a spectrum.
- 5:46 Multiply by a positive gain. Each arrow keeps its angle.
- 5:50 Zero removes a frequency. One leaves it unchanged.
- 5:55 Our bass cut rises gradually from zero to one.
- 6:00 Now add the tones back together with their new amplitudes and original phases.
- 6:05 Listen to the result without bass.
- 6:11 Now suppress the middle band instead.
- 6:17 The low and high frequencies remain.
- 6:23 Finally, remove the treble.
- 6:29 Listen for the missing hi-hats.
- 6:33 Did you notice the slope near four kilohertz?

## Ringing and the Gibbs phenomenon

- 6:37 Here is the treble cut we just heard, up close.
- 6:41 Why not simply set everything above four kilohertz to zero?
- 6:47 Try that sharp cut on a signal that jumps to one and stays there.
- 6:51 Remove the high frequencies and add the remaining waves back together.
- 6:56 The result swings past one. Those ripples were absent from the input.
- 7:01 What if we keep more high frequencies?
- 7:06 Watch the red peak as the cutoff rises.
- 7:11 It moves closer to the jump, but still overshoots by almost nine percent.
- 7:16 This persistent overshoot is the Gibbs phenomenon.
- 7:21 At the same cutoff, try our equalizer's gradual transition.
- 7:25 The first peak barely changes. Look at the smaller ripples to its right.
- 7:29 Here they are magnified. The green curve settles faster.
- 7:33 The tradeoff is a wider band of partially attenuated frequencies.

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
- 8:25 So far we've used these sliders to change the balance of a song.
- 8:29 Could we use them to clean up a voice recording?

## White noise

- 8:33 Listen to the background before the speaker starts.
- 8:36 Which slider would you try? Let's turn down the treble.
- 8:40 Some hiss remains. Cutting more bands would weaken the voice too.
- 8:45 What if we changed the gain as the speaker talks and pauses?
- 8:49 Each column shows a brief moment. Brighter means louder.
- 8:53 Remember our equalizer? We can run it on tiny pieces of speech.
- 8:57 Take 46 milliseconds of sound and use Fourier to get its spectrum.
- 9:02 Look at the same frequency in two different slices.
- 9:05 At three seconds its level is close to the hiss we measured before speech began.
- 9:09 The filter keeps just two and a half percent of its amplitude.
- 9:13 Later the sound is much stronger. We keep almost all of it.
- 9:17 As before, we change the length of each arrow and keep its angle.
- 9:21 The inverse transform turns each edited spectrum back into a short wave.
- 9:25 Where the waves overlap, we combine them to recover continuous speech.
- 9:28 Quiet speech can fade with the hiss. Listen for that tradeoff.
- 9:31 Before filtering.
- 9:33 -
- 9:38 After filtering. Listen to the pauses between words.
- 9:42 -

## Selective suppression

- 9:47 Can you hear two different signals behind the voice?
- 9:49 -
- 9:56 We have one microphone recording. Can a network tell which sounds are present?
- 10:01 Every 46 millisecond window gives us a spectrum. We keep five peak strengths.
- 10:04 Watch how the pattern changes when the bell rings.
- 10:08 Both use 1,880 hertz. One number would be ambiguous.
- 10:12 How does the network learn these patterns? We generate 120 examples.
- 10:16 Each has background noise and five random tones.
- 10:20 We add an alarm, a bell, both, or neither. We know the answers because we mixed them.
- 10:26 We vary pitch and volume so the examples differ.
- 10:30 We adjust the weights to reduce prediction errors over 1,400 training steps.
- 10:34 Each of the twelve hidden units combines all five inputs.
- 10:38 Two outputs score the alarm and the bell independently.
- 10:42 Now the bell score rises. Both detectors can be active at once.
- 10:46 We smooth the scores across nearby windows to reduce false triggers.
- 10:50 Run this on every slice of the recording. The bars show when each sound is detected.
- 10:56 Detection tells us when. How do we actually turn a sound down?
- 11:00 We lower the gain around its three frequencies during those moments.
- 11:04 Inverse Fourier transforms turn those estimates into tracks.
- 11:07 First, listen with everything on.
- 11:09 -
- 11:14 Turn down the alarm. Listen for both bells.
- 11:17 -
- 11:21 Now keep the alarm and turn down the bell.
- 11:24 -
- 11:28 Turn both down. Some traces remain in the speech.
- 11:32 -
