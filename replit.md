# Overview

This is a Telegram trading bot for Deriv's synthetic indices (Boom & Crash markets) that provides automated trading signals using advanced technical analysis. The bot connects to Deriv's WebSocket API to fetch real-time market data, performs technical analysis using multiple indicators (RSI, MACD, moving averages, Bollinger Bands), and sends formatted trading signals via Telegram. The system is designed to monitor multiple Boom/Crash symbols simultaneously and generate signals at configurable intervals.

# User Preferences

Preferred communication style: Simple, everyday language.
User's Telegram CHAT_ID: 5086411410 (configured and working)
Project evolution: From personal bot to educational multi-client system for Hotmart course
REGLA CLAVE DEL INSTRUCTOR: Cerrar operaciones después de 13 velas si no hay reacción favorable
Focus: Educational trading bot with comprehensive risk management for course students
Target: Hotmart course students learning Deriv synthetic indices trading

# System Architecture

## Core Components

The application follows a modular architecture with clear separation of concerns:

**Main Application (`main.py`)**: Entry point that orchestrates the bot lifecycle, handles graceful shutdown, and manages the overall application state.

**Bot Handler (`bot_handler.py`)**: Manages Telegram bot interactions, command processing, and message formatting. Handles user commands and coordinates with other components to deliver trading signals.

**Deriv API Client (`deriv_api.py`)**: WebSocket client for real-time communication with Deriv's trading platform. Manages connection state, authentication, data subscriptions, and historical data retrieval.

**Signal Generator (`signal_generator.py`)**: Core business logic that combines technical analysis results into actionable trading signals. Determines signal strength and formats messages for user consumption.

**Technical Analysis (`technical_analysis.py`)**: Performs mathematical calculations for trading indicators using pandas and pandas-ta. Calculates RSI, MACD, moving averages, and other technical indicators.

**Configuration (`config.py`)**: Centralized configuration management using environment variables for API tokens, trading parameters, and system settings.

**Utilities (`utils.py`)**: Shared helper functions for logging setup, price formatting, and common operations.

## Data Flow

1. Deriv API client establishes WebSocket connection and subscribes to market data
2. Historical and real-time price data flows into the technical analysis module
3. Signal generator processes technical indicators to determine trading signals
4. Formatted signals are sent via Telegram bot to configured chat/channel
5. System maintains connection health and handles reconnection automatically

## Error Handling

The system implements comprehensive error handling with automatic reconnection for WebSocket connections, graceful degradation when data is unavailable, and detailed logging for monitoring and debugging purposes.

## Configuration Management

All sensitive data and configurable parameters are managed through environment variables, including Telegram bot tokens, Deriv API credentials, trading symbols, signal intervals, and technical indicator parameters.

# External Dependencies

## APIs and Services

**Deriv WebSocket API**: Primary data source for real-time and historical market data for Boom/Crash synthetic indices. Requires API token for authentication and supports multiple symbol subscriptions.

**Telegram Bot API**: Used for sending trading signals and handling user commands. Requires bot token from BotFather and chat ID for message delivery.

## Python Libraries

**python-telegram-bot**: Framework for Telegram bot development and message handling

**websocket-client/websockets**: WebSocket communication with Deriv API

**pandas**: Data manipulation and analysis for price data processing

**pandas-ta**: Technical analysis indicators library for RSI, MACD, moving averages calculations

**python-dotenv**: Environment variable management for configuration

**asyncio**: Asynchronous programming support for concurrent operations

## Environment Configuration

The system requires the following environment variables:
- `BOT_TOKEN`: Telegram bot authentication token
- `CHAT_ID`: Target chat/channel for signal delivery
- `DERIV_APP_ID`: Deriv application identifier
- `DERIV_API_TOKEN`: Deriv API authentication token
- `SYMBOLS`: Comma-separated list of trading symbols to monitor
- `SIGNAL_INTERVAL`: Time interval between signal generation cycles
- `AUTO_SIGNALS`: Enable/disable automatic signal generation