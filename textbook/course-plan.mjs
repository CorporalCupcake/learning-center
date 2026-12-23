// Each unit opens with the listing decision in its manuscript. Numbers refer to
// the original ordered lesson catalogue. Strings identify chapter manuscripts
// by file stem or a named workshop. Keep a topic in one place in the path.
const range = (a, b) => Array.from({length: b - a + 1}, (_, i) => a + i);
export const plan = [
  ['01', 'Decisions, data and code',
    'learn', 129, 130, '34', 'code', 14, 13, '01', ...range(9, 12), 'labels'],
  ['02', 'From a table to a prediction',
    'geometry', 1, 15, 16, 17, 18, 'neighbors'],
  ['optimization', 'How models learn',
    2, 'derivative', 'fit'],
  ['statistics', 'Probability and uncertainty',
    3, 4, 'base-rates', ...range(5, 8), '02', '03', 19, 23, 26, '04'],
  ['03', 'Testing and explaining predictions',
    20, 21, 22, 'audit', '10', 24, 25, '11', '12', 177, 178, 179],
  ['04', 'Neural networks and representation learning',
    ...range(42, 46), '05', '08', 'debug', '09', 47, '06', '07', ...range(172, 175)],
  ['05', 'Language, search and assistants',
    ...range(48, 54), '13', 'tokens', ...range(55, 60), 183, '14', ...range(61, 65), '15',
    ...range(66, 70), '16', 176, ...range(162, 171)],
  ['06', 'Signals, forecasts, images and networks',
    '18', ...range(30, 35), '19', 182, '17', '20', 181],
  ['07', 'Decisions under uncertainty',
    '23', 27, '22', 180, 29, '21', 28, '24', ...range(36, 41), 'allocation'],
  ['08', 'Running a model in production',
    ...range(95, 97), '25', 108, 109, '29', ...range(105, 107), '28', ...range(98, 102),
    '26', 103, 104, '27', 'replay', 186],
  ['09', 'Banking, customer protection and model risk',
    ...range(110, 113), '30', 114, 115, 116, 184, 185, '31', ...range(117, 128), '32',
    ...range(71, 94), '33', 'review'],
  ['10', 'Communicating and delivering a project',
    131, 132, 133, '35', '36', ...range(134, 161), '37', 'pilot']
];
