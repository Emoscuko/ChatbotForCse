/**
 * Simple logger utility
 */

const LOG_LEVELS = {
  INFO: 'INFO',
  WARN: 'WARN',
  ERROR: 'ERROR',
  DEBUG: 'DEBUG'
};

function formatMessage(level, message) {
  const timestamp = new Date().toLocaleString('tr-TR');
  return `[${timestamp}] [${level}] ${message}`;
}

function info(message) {
  console.log(formatMessage(LOG_LEVELS.INFO, message));
}

function warn(message) {
  console.warn(formatMessage(LOG_LEVELS.WARN, message));
}

function error(message) {
  console.error(formatMessage(LOG_LEVELS.ERROR, message));
}

function debug(message) {
  if (process.env.DEBUG === 'true') {
    console.log(formatMessage(LOG_LEVELS.DEBUG, message));
  }
}

module.exports = {
  info,
  warn,
  error,
  debug
};
