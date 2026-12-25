// The one word normaliser shared by cue() and scripts/check-cues.mjs (README P5, AC8).
// Rules: Unicode NFC, casefold (lower case), then strip every punctuation mark, symbol and
// space: the inverted marks used in Spanish, the hash sign, periods, commas, colons,
// semicolons, exclamation and question marks and every kind of quote.
// Accents are kept on purpose: a cue word typed without its accent must fail the check.
//
// scripts/check-cues.mjs keeps an identical copy of STRIP and of the function below, checks
// that the two regex sources match, and asserts its copy on every case line listed here.
// Format of a case line: input => expected (input must not contain spaces). The pago case
// is written decomposed (o plus a combining acute accent) to prove the NFC step.
//
//   case: ¡LEAD! => lead
//   case: ¡Leads! => leads
//   case: leads. => leads
//   case: parámetros: => parámetros
//   case: #StoryTime => storytime
//   case: StoryTime, => storytime
//   case: Oruga. => oruga
//   case: ¿Qué? => qué
//   case: clientes, => clientes
//   case: OpenAI, => openai
//   case: mínimo. => mínimo
//   case: “eso”; => eso
//   case: pagó => pagó
//   case: 300% => 300

const STRIP = /[\p{P}\p{S}\s]/gu;

export const normalize = (word: string): string =>
  word.normalize('NFC').toLowerCase().replace(STRIP, '');
