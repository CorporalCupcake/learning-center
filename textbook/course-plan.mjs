// Each unit opens with the listing decision in its manuscript. Numbers refer to
// the original ordered lesson catalogue. Strings identify chapter manuscripts
// by file stem or a named workshop. Keep a topic in one place in the path.
const range = (a, b) => Array.from({length: b - a + 1}, (_, i) => a + i);
export const plan = [
  ['01', 'Data science and statistics',
    'clean-sales', 9, 'spread', 'association', 'sampling', 'labels', 7, 3, 'base-rates', 'learn'],
  ['02', 'From a table to a prediction',
    129, 130, '34', 11, 12, 'geometry', 1, 15, 'sales-audit', 16, 17, 18, 'neighbors'],
  ['optimization', 'How models learn · Python and SQL',
    2, 'derivative', 'code', 14, 13, 10, '01', 'fit'],
  ['statistics', 'Statistical inference and uncertainty',
    4, 5, 6, 8, '02', '03', 19, 23, 26, '04'],
  ['03', 'Testing and explaining predictions',
    20, 21, 22, 'audit', '10', 24, 25, '11', '12', 177, 178, 179],
  ['04', 'Neural networks and representation learning',
    42, 'shared-weights', ...range(43, 46), 'attention-weights', '05', '08', 'debug', '09', 47, '06', '07', ...range(172, 175)],
  ['05', 'Language, search and assistants',
    ...range(48, 54), '13', 89, 'tokens', ...range(55, 60), 183, '14', ...range(61, 65), '15',
    ...range(66, 70), '16', 176, ...range(162, 171)],
  ['06', 'Time series, signals, images and networks',
    'time-series', 30, 31, 'forecast-models', 32, 'forecast-replay', 33, 34, 'forecast-risk', 35, 182, '19', '18', '17', '20', 181],
  ['07', 'Decisions under uncertainty',
    '23', 27, '22', 180, 29, '21', 28, '24', ...range(36, 41), 'allocation'],
  ['08', 'Running a model in production',
    ...range(95, 97), '25', 108, 109, '29', ...range(105, 107), '28', ...range(98, 102),
    '26', 103, 104, '27', 'replay', 186],
  ['09', 'AI safety, fairness and model validation',
    ...range(110, 113), '30', 114, 115, 116, 184, 185, '31', 117, 118, ...range(120, 128), 'review'],
  ['10', 'Reproducing and comparing models',
    132, 133, 'pilot']
];
