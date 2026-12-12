package ast;

import types.*;

public class AstExpNil extends AstExp
{
	public AstExpNil()
	{
		serialNumber = AstNodeSerialNumber.getFresh();
	}

	public Type semantMe()
	{
		return null;
	}
}