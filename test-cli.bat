@echo off
echo Testing CLI connectivity to blockchain nodes...
echo.

echo Testing Litecoin CLI connection...
docker compose exec litecoin litecoin-cli getblockchaininfo
echo.

echo Testing Dogecoin CLI connection...
docker compose exec dogecoin dogecoin-cli getblockchaininfo  
echo.

echo Testing Meowcoin CLI connection...
docker compose exec meowcoin meowcoin-cli getblockchaininfo
echo.

echo Testing wallet generation...
echo Litecoin new address:
docker compose exec litecoin litecoin-cli getnewaddress
echo.

echo Dogecoin new address:
docker compose exec dogecoin dogecoin-cli getnewaddress
echo.

echo Meowcoin new address:
docker compose exec meowcoin meowcoin-cli getnewaddress
echo.

echo CLI tests complete!
pause