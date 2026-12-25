/** Each renderer mounts one server-owned board and returns its cleanup function. */
import * as memory from './memory.js';
import * as orchestra from './orchestra.js';
import * as maze from './maze.js';
import * as splits from './splits.js';
import * as differences from './differences.js';
import * as words from './words.js';

export const games = { memory, orchestra, maze, splits, differences, words };
